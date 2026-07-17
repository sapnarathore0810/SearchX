from flask import Flask, render_template, request, jsonify
import os
import time
import ast
from werkzeug.exceptions import RequestEntityTooLarge
import hashlib
import sqlite3
import traceback
from datetime import datetime
from pathlib import Path
from werkzeug.utils import secure_filename
from config import UPLOAD_DIR
from parser.pdf_parser import parse_pdf
from chunking.smart_chunk import chunk_document
from embeddings.embedding import embed_chunks
from vectordb.database import store_chunks, get_total_chunks_count, clear_database,delete_document_embeddings, synchronize_database, clear_all_data, detect_page_query, get_chunks_by_page
from retrieval.vector_search import search_vector_db
from retrieval.hybrid import hybrid_search
from retrieval.rrf import reciprocal_rank_fusion
from retrieval.reranker import rerank_chunks
from llm.groq_client import generate_answer
from prompts.rag_prompt import RAG_PROMPT_TEMPLATE
from vectordb.database import get_collection
from database import init_db, create_conversation, get_conversation, get_all_conversations, \
    update_conversation_title, delete_conversation, add_message, get_messages, \
    add_document, get_documents, delete_document, update_document_name, document_exists, \
    get_document_by_filename, set_setting, get_setting, get_all_settings, DB_PATH

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_DIR
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 16MB max file size
app.config['ALLOWED_EXTENSIONS'] = {'pdf'}

@app.errorhandler(RequestEntityTooLarge)
def handle_large_file(e):
    return jsonify({
        "success": False,
        "error": "The uploaded PDF is too large. Maximum allowed size is 100 MB."
    }), 413

# Ensure upload directory exists
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# Initialize SQLite database
init_db()

# Synchronize ChromaDB with uploaded PDFs on startup
print("=" * 50)
print("SearchX - Enterprise AI Document Assistant")
print("=" * 50)
synchronize_database()
print("=" * 50)


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


@app.route('/')
def landing():
    return render_template('landing.html')


@app.route('/app')
def main_app():
    return render_template('app.html')


@app.route('/settings')
def settings():
    return render_template('settings.html')


@app.route('/api/upload', methods=['POST'])
def upload_pdf():
    try:
        print("=" * 50)
        print("UPLOAD DEBUG - Request Info:")
        print("=" * 50)
        print("request.files =", request.files)
        print("request.form =", request.form)
        print("keys =", list(request.files.keys()))
        
        if 'files' in request.files:
            files_list = request.files.getlist("files")
            print("Number of uploaded files =", len(files_list))
            for f in files_list:
                print(f"  - filename: {f.filename}")
        else:
            print("'files' key NOT found in request.files")
            print("Available keys:", list(request.files.keys()))
        
        print("=" * 50)
        
        if 'files' not in request.files:
            return jsonify({'error': 'No files uploaded - request.files is empty'}), 400
        
        files = request.files.getlist('files')
        processed_files = []
        failed_files = []
        replaced_files = []
        
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                filepath = UPLOAD_DIR / filename
                
                print("=" * 50)
                print(f"Processing: {filename}")
                print("=" * 50)
                
                # STEP 1
                print("STEP 1")
                print("allowed_file =", allowed_file(file.filename))
                
                try:
                    # Check if document with same filename exists
                    existing_doc = get_document_by_filename(filename)
                    
                    # If exists, delete old version first
                    if existing_doc:
                        print(f"Replacing existing document - {filename}")
                        # Remove old embeddings
                        delete_document_embeddings(filename)
                        # Delete old SQLite record
                        conn = sqlite3.connect(DB_PATH)
                        cursor = conn.cursor()
                        cursor.execute('DELETE FROM documents WHERE id = ?', (existing_doc['id'],))
                        conn.commit()
                        conn.close()
                        # Delete old PDF file
                        if filepath.exists():
                            filepath.unlink()
                        replaced_files.append(filename)
                    
                    # STEP 2
                    print("STEP 2")
                    print("Saving PDF...")
                    print(filepath)
                    
                    file.save(filepath)
                    print("PDF saved successfully")
                    
                    # Compute SHA256 hash
                    sha256_hash = hashlib.sha256()
                    with open(filepath, 'rb') as f:
                        for chunk in iter(lambda: f.read(4096), b''):
                            sha256_hash.update(chunk)
                    file_hash = sha256_hash.hexdigest()
                    print(f"Hash computed - {file_hash[:16]}...")
                    
                    # Check if document with same hash exists (duplicate content)
                    if document_exists(file_hash):
                        print(f"Duplicate content detected - {filename}")
                        failed_files.append(f"{filename}: Duplicate content")
                        os.remove(filepath)
                        continue
                    
                    # STEP 3
                    print("STEP 3")
                    print("Parsing PDF...")
                    
                    parsed_pages = parse_pdf(filepath)
                    print("Pages extracted:", len(parsed_pages))
                    
                    if not parsed_pages:
                        print("ERROR: parse_pdf returned 0 pages")
                        failed_files.append(f"{filename}: Failed to parse (no pages)")
                        os.remove(filepath)
                        continue
                    
                    # STEP 4
                    print("STEP 4")
                    print("Chunking document...")
                    
                    chunks = chunk_document(filename, parsed_pages)
                    print("Chunks created:", len(chunks))
                    
                    if not chunks:
                        print("ERROR: chunk_document returned 0 chunks")
                        failed_files.append(f"{filename}: chunk_document returned 0 chunks")
                        os.remove(filepath)
                        continue
                    
                    # STEP 5
                    print("STEP 5")
                    print("Generating embeddings...")
                    
                    embedded = embed_chunks(chunks)
                    print("Embeddings:", len(embedded))
                    
                    if not embedded:
                        print("ERROR: embed_chunks returned 0 embeddings")
                        failed_files.append(f"{filename}: embed_chunks returned 0 embeddings")
                        os.remove(filepath)
                        continue
                    
                    # STEP 6
                    print("STEP 6")
                    print("Saving to ChromaDB...")
                    store_chunks(embedded)
                    print("ChromaDB saved")
                    
                    # STEP 7
                    print("STEP 7")
                    print("Saving metadata into SQLite...")
                    doc_id = add_document(filename, len(chunks), str(filepath), file_hash, len(parsed_pages))
                    print("SQLite saved - doc_id:", doc_id)
                    
                    # STEP 8
                    processed_files.append(filename)
                    print("SUCCESS:", processed_files)
                    
                except Exception as e:
                    import traceback
                    traceback.print_exc()
                    print("FAILED AT:", filename)
                    print(e)
                    failed_files.append(f"{filename}: {str(e)}")
                    if filepath.exists():
                        os.remove(filepath)
            else:
                print(f"SKIPPED: {filename} - allowed_file check failed or file is None")
        
        print("Final processed_files =", processed_files)
        
        # Synchronize database and return updated stats
        try:
            stats = synchronize_database()
            print(f"UPLOAD: synchronize_database() completed")
        except Exception as e:
            print(f"UPLOAD STEP FAILED: synchronize_database()")
            traceback.print_exc()
            return jsonify({
                "success": False,
                "error": "synchronize_database() failed",
                "details": str(e)
            }), 500
        
        return jsonify({
            'success': True,
            'processed_files': processed_files,
            'failed_files': failed_files,
            'replaced_files': replaced_files,
            'total_chunks': get_total_chunks_count(),
            'documents': get_documents(),
            'stats': stats
        })
        
    except Exception as e:
        # Print full traceback
        print("=" * 50)
        print("UPLOAD ERROR - Full Traceback:")
        print("=" * 50)
        traceback.print_exc()
        print("=" * 50)
        print(f"Exception message: {str(e)}")
        print(f"Current working directory: {os.getcwd()}")
        print(f"Upload directory: {UPLOAD_DIR}")
        print(f"Upload directory exists: {UPLOAD_DIR.exists()}")
        print("=" * 50)
        
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500


@app.route('/api/query', methods=['POST'])
def query():
    data = request.json
    question = data.get('question', '')
    conversation_id = data.get('conversation_id')
    conversation_history = data.get('conversation_history', [])
    
    if not question:
        return jsonify({'error': 'No question provided'}), 400
    
    db_chunks_count = get_total_chunks_count()
    if db_chunks_count == 0:
        return jsonify({'error': 'No documents in database. Please upload PDFs first.'}), 400
    
    try:
        start_time = time.time()
        
        # Get currently uploaded PDFs
        uploaded_pdfs = list(UPLOAD_DIR.glob("*.pdf")) if UPLOAD_DIR.exists() else []
        uploaded_filenames = set(pdf.name for pdf in uploaded_pdfs)
        
        # Check if query is page-specific
        page_number = detect_page_query(question)
        
        if page_number is not None:
            # Page-specific query: use metadata filtering
            print(f"Page-specific query detected. Using metadata filtering for page {page_number}")
            final_chunks = get_chunks_by_page(page_number, uploaded_filenames)
            
            if not final_chunks:
                return jsonify({'error': f'No content found on page {page_number} in the uploaded documents.'}), 400
            
            # Skip reranking for page-specific queries - send all chunks from that page
            print(f"Sending {len(final_chunks)} chunks from page {page_number} to LLM")
        else:
            # Semantic query: use hybrid retrieval pipeline
            print("Semantic query detected. Using hybrid retrieval pipeline")
            
            # Load all stored chunks
            collection = get_collection()
            raw = collection.get(include=["documents", "metadatas"])
            all_stored_chunks = []
            
            if raw and raw["documents"]:
                for doc_text, meta in zip(raw["documents"], raw["metadatas"]):
                    # Only include chunks from documents that currently exist
                    doc_name = meta.get("document")
                    if doc_name and doc_name in uploaded_filenames:
                        all_stored_chunks.append({
                            "text": doc_text,
                            "document": doc_name,
                            "page": meta["page"],
                            "chunk_id": meta["chunk_id"]
                        })
            
            if not all_stored_chunks:
                return jsonify({'error': 'No chunks found in database. Please upload and process documents first.'}), 400
            
            # Run retrieval pipeline
            results = hybrid_search(question, all_stored_chunks, top_k=10)
            rrf_results = reciprocal_rank_fusion(results["vector"], results["bm25"])
            reranked_top10 = rerank_chunks(question, rrf_results, top_k=10)
            final_chunks = reranked_top10[:5]
        
        # Generate answer with conversation history
        groq_response = generate_answer(question, final_chunks, RAG_PROMPT_TEMPLATE, conversation_history)
        
        response_time = round(time.time() - start_time, 2)
        
        # Save messages to database
        if conversation_id:
            add_message(conversation_id, 'user', question)
            sources_list = groq_response.get('sources', [])
            pages_list = [s.get('page') for s in sources_list] if sources_list else []
            add_message(conversation_id, 'assistant', groq_response["answer"], 
                       str(sources_list), str(pages_list))
        
        # Build retrieval details based on query type
        if page_number is not None:
            retrieval_details = {
                'query_type': 'page_specific',
                'page_number': page_number,
                'retrieved_chunks': len(final_chunks),
                'sent_to_llm': len(final_chunks),
                'response_time': response_time
            }
        else:
            retrieval_details = {
                'query_type': 'semantic',
                'vector_count': len(results["vector"]),
                'bm25_count': len(results["bm25"]),
                'hybrid_count': len(results["hybrid"]),
                'rrf_count': len(rrf_results),
                'reranked_count': len(reranked_top10),
                'sent_to_llm': len(final_chunks),
                'response_time': response_time
            }
        
        return jsonify({
            'success': True,
            'answer': groq_response["answer"],
            'sources': groq_response["sources"],
            'retrieval_details': retrieval_details
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/clear', methods=['POST'])
def clear_db():
    try:
        clear_database()
        return jsonify({'success': True, 'message': 'Database cleared'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/clear_database', methods=['POST'])
def clear_all_data_api():
    """Clear all data: ChromaDB, uploaded PDFs, and SQLite documents."""
    try:
        # Clear ChromaDB and uploaded PDFs
        clear_all_data()
        
        # Clear documents from SQLite
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM documents')
        conn.commit()
        conn.close()
        
        # Re-synchronize
        stats = synchronize_database()
        
        return jsonify({
            'success': True,
            'message': 'All data cleared successfully',
            'stats': stats
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/status')
def status():
    return jsonify({
        'total_chunks': get_total_chunks_count()
    })


# Conversation API endpoints
@app.route('/api/conversations', methods=['GET'])
def get_conversations_api():
    conversations = get_all_conversations()
    return jsonify({'conversations': conversations})


@app.route('/api/conversations', methods=['POST'])
def create_conversation_api():
    data = request.json
    title = data.get('title', 'New Chat')
    conversation_id = create_conversation(title)
    return jsonify({'conversation_id': conversation_id, 'title': title})


@app.route('/api/conversations/<int:conversation_id>', methods=['GET'])
def get_conversation_api(conversation_id):
    conversation = get_conversation(conversation_id)
    if not conversation:
        return jsonify({'error': 'Conversation not found'}), 404
    messages = get_messages(conversation_id)
    return jsonify({'conversation': conversation, 'messages': messages})


@app.route('/api/conversations/<int:conversation_id>', methods=['DELETE'])
def delete_conversation_api(conversation_id):
    delete_conversation(conversation_id)
    return jsonify({'success': True})


@app.route('/api/conversations/<int:conversation_id>/title', methods=['PUT'])
def update_conversation_title_api(conversation_id):
    data = request.json
    title = data.get('title')
    update_conversation_title(conversation_id, title)
    return jsonify({'success': True})


# Document API endpoints
@app.route('/api/documents', methods=['GET'])
def get_documents_api():
    documents = get_documents()
    return jsonify({'documents': documents})


@app.route('/api/documents/<int:doc_id>', methods=['DELETE'])
def delete_document_api(doc_id):
    filename = delete_document(doc_id)
    if filename:
        # Remove embeddings from ChromaDB
        delete_document_embeddings(filename)
    
    # Synchronize database and return updated stats
    stats = synchronize_database()
    
    return jsonify({
        'success': True,
        'stats': stats,
        'documents': get_documents(),
        'total_chunks': get_total_chunks_count()
    })


@app.route('/api/documents/<int:doc_id>/rename', methods=['PUT'])
def rename_document_api(doc_id):
    data = request.json
    new_name = data.get('name')
    update_document_name(doc_id, new_name)
    return jsonify({'success': True})


# Settings API endpoints
@app.route('/api/settings', methods=['GET'])
def get_settings_api():
    settings = get_all_settings()
    return jsonify({'settings': settings})


@app.route('/api/settings', methods=['PUT'])
def update_settings_api():
    data = request.json
    for key, value in data.items():
        set_setting(key, value)
    return jsonify({'success': True})


# Export API endpoint
@app.route('/api/conversations/<int:conversation_id>/export/<format>', methods=['GET'])
def export_conversation(conversation_id, format):
    conversation = get_conversation(conversation_id)
    if not conversation:
        return jsonify({'error': 'Conversation not found'}), 404
    
    messages = get_messages(conversation_id)
    
    if format == 'txt':
        content = f"Conversation: {conversation['title']}\n\n"
        for msg in messages:
            content += f"{msg['role'].upper()}: {msg['message']}\n\n"
        return jsonify({'content': content, 'filename': f"{conversation['title']}.txt"})
    elif format == 'markdown':
        content = f"# {conversation['title']}\n\n"
        for msg in messages:
            content += f"**{msg['role'].upper()}**: {msg['message']}\n\n"
        return jsonify({'content': content, 'filename': f"{conversation['title']}.md"})
    else:
        return jsonify({'error': 'Invalid format'}), 400


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

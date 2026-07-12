import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "searchx.db"


def init_db():
    """Initialize SQLite database with conversations and messages tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Conversations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            message TEXT NOT NULL,
            sources TEXT,
            pages TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id) REFERENCES conversations (id) ON DELETE CASCADE
        )
    ''')
    
    # Documents table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            chunks_count INTEGER DEFAULT 0,
            file_path TEXT,
            file_hash TEXT UNIQUE,
            page_count INTEGER
        )
    ''')
    
    # Add missing columns if they don't exist (for existing databases)
    print("Checking for required columns in documents table...")
    
    try:
        cursor.execute('ALTER TABLE documents ADD COLUMN file_hash TEXT')
        print("Added file_hash column")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e).lower() or "column already exists" in str(e).lower():
            print("file_hash column already exists")
        else:
            print(f"Error adding file_hash column: {e}")
    
    # Create unique index on file_hash
    try:
        cursor.execute('CREATE UNIQUE INDEX IF NOT EXISTS idx_documents_file_hash ON documents(file_hash)')
        print("Created unique index on file_hash")
    except sqlite3.OperationalError as e:
        print(f"Error creating index on file_hash: {e}")
    
    try:
        cursor.execute('ALTER TABLE documents ADD COLUMN page_count INTEGER DEFAULT 0')
        print("Added page_count column")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e).lower() or "column already exists" in str(e).lower():
            print("page_count column already exists")
        else:
            print(f"Error adding page_count column: {e}")
    
    # Verify final schema
    print("Verifying documents table schema...")
    cursor.execute('PRAGMA table_info(documents)')
    columns = cursor.fetchall()
    print("Final documents table schema:")
    for col in columns:
        print(f"  - {col[1]} ({col[2]})")
    
    # Verify indexes
    print("Verifying documents table indexes...")
    cursor.execute('PRAGMA index_list(documents)')
    indexes = cursor.fetchall()
    print("Documents table indexes:")
    for idx in indexes:
        print(f"  - {idx[1]} (unique: {idx[2]})")
    
    # Settings table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    
    conn.commit()
    conn.close()


def get_db_connection():
    """Get a database connection."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Conversation operations
def create_conversation(title):
    """Create a new conversation."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO conversations (title) VALUES (?)',
        (title,)
    )
    conn.commit()
    conversation_id = cursor.lastrowid
    conn.close()
    return conversation_id


def get_conversation(conversation_id):
    """Get a conversation by ID."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM conversations WHERE id = ?', (conversation_id,))
    conversation = cursor.fetchone()
    conn.close()
    return dict(conversation) if conversation else None


def get_all_conversations():
    """Get all conversations ordered by updated_at desc."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM conversations ORDER BY updated_at DESC')
    conversations = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return conversations


def update_conversation_title(conversation_id, title):
    """Update conversation title."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE conversations SET title = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
        (title, conversation_id)
    )
    conn.commit()
    conn.close()


def delete_conversation(conversation_id):
    """Delete a conversation and all its messages."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM messages WHERE conversation_id = ?', (conversation_id,))
    cursor.execute('DELETE FROM conversations WHERE id = ?', (conversation_id,))
    conn.commit()
    conn.close()


def update_conversation_timestamp(conversation_id):
    """Update conversation timestamp."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?',
        (conversation_id,)
    )
    conn.commit()
    conn.close()


# Message operations
def add_message(conversation_id, role, message, sources=None, pages=None):
    """Add a message to a conversation."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''INSERT INTO messages (conversation_id, role, message, sources, pages)
           VALUES (?, ?, ?, ?, ?)''',
        (conversation_id, role, message, 
         str(sources) if sources else None, 
         str(pages) if pages else None)
    )
    conn.commit()
    message_id = cursor.lastrowid
    update_conversation_timestamp(conversation_id)
    conn.close()
    return message_id


def get_messages(conversation_id):
    """Get all messages for a conversation."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'SELECT * FROM messages WHERE conversation_id = ? ORDER BY timestamp ASC',
        (conversation_id,)
    )
    messages = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return messages


def delete_message(message_id):
    """Delete a message."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('DELETE FROM messages WHERE id = ?', (message_id,))
    conn.commit()
    conn.close()


# Document operations
def add_document(filename, chunks_count, file_path=None, file_hash=None, page_count=None):
    """Add a document to the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            '''INSERT INTO documents (filename, chunks_count, file_path, file_hash, page_count)
               VALUES (?, ?, ?, ?, ?)''',
            (filename, chunks_count, file_path, file_hash, page_count)
        )
        conn.commit()
        doc_id = cursor.lastrowid
        conn.close()
        return doc_id
    except sqlite3.IntegrityError:
        # Document with this hash already exists
        conn.close()
        return None

def document_exists(file_hash):
    """Check if a document with the given hash already exists."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT id FROM documents WHERE file_hash = ?', (file_hash,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


def get_document_by_filename(filename):
    """Get a document by filename."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM documents WHERE filename = ?', (filename,))
    doc = cursor.fetchone()
    conn.close()
    return dict(doc) if doc else None


def get_documents():
    """Get all documents."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM documents ORDER BY upload_date DESC')
    documents = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return documents


def delete_document(doc_id):
    """Delete a document and return its filename for ChromaDB cleanup."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT filename FROM documents WHERE id = ?', (doc_id,))
    doc = cursor.fetchone()
    
    if doc:
        filename = doc['filename']
        cursor.execute('DELETE FROM documents WHERE id = ?', (doc_id,))
        conn.commit()
        conn.close()
        
        # Delete the PDF file if it exists
        from config import UPLOAD_DIR
        pdf_path = UPLOAD_DIR / filename
        if pdf_path.exists():
            pdf_path.unlink()
        
        return filename
    else:
        conn.close()
        return None


def update_document_name(doc_id, new_name):
    """Update document name."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        'UPDATE documents SET filename = ? WHERE id = ?',
        (new_name, doc_id)
    )
    conn.commit()
    conn.close()


# Settings operations
def set_setting(key, value):
    """Set a setting value."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)''',
        (key, value)
    )
    conn.commit()
    conn.close()


def get_setting(key, default=None):
    """Get a setting value."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT value FROM settings WHERE key = ?', (key,))
    row = cursor.fetchone()
    conn.close()
    return row['value'] if row else default


def get_all_settings():
    """Get all settings as a dictionary."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM settings')
    settings = {row['key']: row['value'] for row in cursor.fetchall()}
    conn.close()
    return settings

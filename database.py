import sqlite3
import os
from datetime import datetime

# Database file path
DB_PATH = 'patient_records.db'

def init_db():
    """Initialize the database with required tables if they don't exist"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        
        # Create patients table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT UNIQUE NOT NULL,
            name TEXT,
            age INTEGER,
            gender TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        
        # Create patient_notes table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS patient_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT NOT NULL,
            note TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
        )
        ''')
        
        # Create patient_risk_factors table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS patient_risk_factors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id TEXT NOT NULL,
            risk_factor TEXT NOT NULL,
            risk_level TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients (patient_id)
        )
        ''')
        
        conn.commit()

def add_patient(patient_id, name=None, age=None, gender=None):
    """Add a new patient to the database"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('''
            INSERT INTO patients (patient_id, name, age, gender)
            VALUES (?, ?, ?, ?)
            ''', (patient_id, name, age, gender))
            conn.commit()
            return True
        except sqlite3.IntegrityError as e:
            print(f"Patient with ID {patient_id} already exists. Use update_patient_info to update.")
            return False
        except Exception as e:
            print(f"Error adding patient: {e}")
            return False

def update_patient_info(patient_id, name=None, age=None, gender=None):
    """Update an existing patient's information or create a new patient if not exists"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            # First, check if the patient exists
            cursor.execute("SELECT 1 FROM patients WHERE patient_id = ?", (patient_id,))
            patient_exists = cursor.fetchone() is not None
            
            if not patient_exists:
                # If patient doesn't exist, create a new record
                return add_patient(patient_id, name, age, gender)
                
            # Build the update query dynamically based on provided fields
            update_fields = []
            params = []
            
            if name is not None:
                update_fields.append("name = ?")
                params.append(name)
            if age is not None:
                update_fields.append("age = ?")
                params.append(age)
            if gender is not None:
                update_fields.append("gender = ?")
                params.append(gender)
                
            if not update_fields:
                return False  # Nothing to update
                
            update_fields.append("updated_at = CURRENT_TIMESTAMP")
            
            query = f"""
            UPDATE patients 
            SET {', '.join(update_fields)}
            WHERE patient_id = ?
            """
            params.append(patient_id)
            
            cursor.execute(query, params)
            conn.commit()
            return cursor.rowcount > 0
            
        except Exception as e:
            print(f"Error updating patient: {e}")
            return False

def add_patient_note(patient_id, note):
    """Add a new note for a patient"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            cursor.execute('''
            INSERT INTO patient_notes (patient_id, note)
            VALUES (?, ?)
            ''', (patient_id, note))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error adding note: {e}")
            return None

def get_patient_notes(patient_id):
    """Retrieve all notes for a patient"""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
        SELECT * FROM patient_notes 
        WHERE patient_id = ? 
        ORDER BY created_at DESC
        ''', (patient_id,))
        return [dict(row) for row in cursor.fetchall()]

def get_patient_info(patient_id):
    """Retrieve patient information with additional details"""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get basic patient info
        cursor.execute('''
        SELECT p.*, 
               (SELECT COUNT(*) FROM patient_notes WHERE patient_id = ?) as note_count,
               (SELECT created_at FROM patient_notes 
                WHERE patient_id = ? 
                ORDER BY created_at DESC LIMIT 1) as last_note_date
        FROM patients p
        WHERE p.patient_id = ?
        ''', (patient_id, patient_id, patient_id))
        
        result = cursor.fetchone()
        if not result:
            return None
            
        # Convert to dict and format dates
        patient_info = dict(result)
        
        # Get risk factors
        cursor.execute('''
        SELECT risk_factor, risk_level 
        FROM patient_risk_factors 
        WHERE patient_id = ?
        ORDER BY created_at DESC
        ''', (patient_id,))
        
        patient_info['risk_factors'] = [dict(row) for row in cursor.fetchall()]
        
        return patient_info

def save_risk_factors(patient_id, risk_factors):
    """Save patient's risk factors to the database"""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        try:
            # Delete existing risk factors for this patient
            cursor.execute('DELETE FROM patient_risk_factors WHERE patient_id = ?', (patient_id,))
            
            # Insert new risk factors
            for factor in risk_factors:
                factor_name = factor.get('factor', '')
                risk_level = factor.get('risk_level', 'Medium')
                
                cursor.execute('''
                INSERT INTO patient_risk_factors (patient_id, risk_factor, risk_level)
                VALUES (?, ?, ?)
                ''', (patient_id, factor_name, risk_level))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error saving risk factors: {e}")
            return False

def get_risk_factors(patient_id):
    """Retrieve patient's risk factors from the database"""
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
        SELECT risk_factor, risk_level 
        FROM patient_risk_factors 
        WHERE patient_id = ?
        ORDER BY created_at DESC
        ''', (patient_id,))
        return [dict(row) for row in cursor.fetchall()]

# Initialize the database when this module is imported
init_db()

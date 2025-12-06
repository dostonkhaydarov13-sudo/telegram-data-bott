import sys
from database import engine, SessionLocal, init_db
from models import Person

BATCH_SIZE = 10000

def parse_line(line):
    parts = line.strip().split(',')
    if len(parts) < 12:
        return None
    
    try:
        return {
            'record_id': int(parts[0]) if parts[0].isdigit() else None,
            'first_name': parts[1] if len(parts) > 1 else '',
            'last_name': parts[2] if len(parts) > 2 else '',
            'middle_initial': parts[3] if len(parts) > 3 else '',
            'dob': parts[5] if len(parts) > 5 else '',
            'address': parts[6] if len(parts) > 6 else '',
            'city': parts[7] if len(parts) > 7 else '',
            'county': parts[8] if len(parts) > 8 else '',
            'state': parts[9] if len(parts) > 9 else '',
            'zip_code': parts[10] if len(parts) > 10 else '',
            'phone': parts[11] if len(parts) > 11 else '',
            'aka1': parts[12] if len(parts) > 12 else '',
            'aka2': parts[13] if len(parts) > 13 else '',
            'aka3': parts[14] if len(parts) > 14 else '',
            'alt_dob1': parts[15] if len(parts) > 15 else '',
            'alt_dob2': parts[16] if len(parts) > 16 else '',
            'alt_dob3': parts[17] if len(parts) > 17 else '',
            'ssn': parts[-1] if len(parts) > 11 else '',
        }
    except Exception as e:
        print(f"Error parsing line: {e}")
        return None

def import_file(filename):
    print("Initializing database...")
    init_db()
    
    session = SessionLocal()
    batch = []
    total_imported = 0
    errors = 0
    
    print(f"Starting import from {filename}...")
    
    try:
        with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
            header = f.readline()
            print(f"Header: {header[:100]}...")
            
            for line_num, line in enumerate(f, start=2):
                if not line.strip():
                    continue
                    
                data = parse_line(line)
                if data:
                    person = Person(**data)
                    batch.append(person)
                else:
                    errors += 1
                
                if len(batch) >= BATCH_SIZE:
                    session.bulk_save_objects(batch)
                    session.commit()
                    total_imported += len(batch)
                    print(f"Imported {total_imported:,} records... (errors: {errors})")
                    batch = []
            
            if batch:
                session.bulk_save_objects(batch)
                session.commit()
                total_imported += len(batch)
        
        print(f"\n✅ Import complete!")
        print(f"Total records imported: {total_imported:,}")
        print(f"Total errors: {errors}")
        
    except Exception as e:
        print(f"Error during import: {e}")
        session.rollback()
    finally:
        session.close()

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python import_data.py <filename>")
        print("Example: python import_data.py data.txt")
    else:
        import_file(sys.argv[1])

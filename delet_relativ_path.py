from pathlib        import Path
from config         import DB_PATH
import sqlite3


def main():

    connection = sqlite3.connect(DB_PATH)

    rows = connection.execute("SELECT DISTINCT file_path FROM document_lines").fetchall()

    for row in rows:
        file_path = row[0]
        if Path(file_path).is_absolute():
            pass
        else:
            connection.execute("DELETE from document_lines WHERE file_path = ?",(file_path,))
            connection.execute("DELETE from document_fts WHERE file_path = ?",(file_path,))
    
    connection.commit()
    connection.close()

main()
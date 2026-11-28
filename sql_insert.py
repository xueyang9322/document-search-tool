from pathlib        import Path
from file_reader    import read_lines
from pdf_reader     import read_pdf_pages
from pypdf.errors   import PdfReadError
from pypdf.errors   import FileNotDecryptedError
from config         import DB_PATH
import sqlite3

#file_path = r"D:\800 Code\Python_learn\document_search\andres\notes.txt"


def get_folder_path():
    print("\n" + "=" * 54)
    print("导入或更新文档")
    print("=" * 54)
    folder_input = input("请输入文件夹路径（留空使用当前工作目录）：")
    folder_input = folder_input.strip()

    if folder_input == "":
        folder_path = Path(".").resolve()
    else:
        folder_path = Path(folder_input).resolve()
    print(f"\n所选文件夹：{folder_path}")

    if not folder_path.exists():
        print("\n[路径无效] 该路径不存在。\n")
        return None

    if not folder_path.is_dir():
        print("\n[路径无效] 请选择文件夹，不能选择单个文件。\n")
        return None

    return folder_path

# PDF
#   records = [
#       (1, 1, "第一页的第一行"),
#       (1, 2, "第一页的第二行"),
#       (2, 1, "第二页的第一行"),
#   ]  

# TXT
#   records = [
#       (None, 1, "第一行"),
#       (None, 2, "第二行"),
#   ]

def save_file_lines(file_path,record):
    connection = sqlite3.connect(DB_PATH)
    

    try:
        # 创建数据库数据库一共三列 1. 文件路径 2. 行号 3. 内容
        connection.execute("""
            CREATE TABLE IF NOT EXISTS document_lines(
            file_path TEXT,
            page_number INTEGER,
            line_number INTEGER,
            content TEXT
            )
        """)

        columns = connection.execute("PRAGMA table_info(document_lines)").fetchall()
        
        column_exist = 0
        for column in columns:
            if column[1] == "page_number":
                column_exist = 1
        if column_exist == 0:
            connection.execute("ALTER TABLE document_lines ADD COLUMN page_number INTEGER")

        # 如果sql库中已经存在同一路径下的同一页的文件信息，就把旧信息删除然后写入新信息
        connection.execute(
            "DELETE FROM document_lines WHERE file_path = ?",
            (file_path,)
        )

        for lines in record:
            page_number = lines[0]
            line_number = lines[1]
            content     = lines[2]

            connection.execute(
                """INSERT INTO document_lines (file_path,page_number,line_number,content) 
                VALUES (?,?,?,?)""",
                (file_path,page_number,line_number,content)
            )
        connection.commit()
            
    except sqlite3.Error as error:
        connection.rollback()
        raise error

    finally:
        #connection.execute("DROP TABLE IF EXISTS document_lines")
        connection.close()

def fts5_create():
    connection = sqlite3.connect(DB_PATH)
    try:
        connection.execute("CREATE VIRTUAL TABLE IF NOT EXISTS document_fts USING fts5(file_path UNINDEXED,page_number UNINDEXED,line_number UNINDEXED,content)")

        records = connection.execute("SELECT file_path,page_number,line_number,content FROM document_lines ORDER BY file_path, page_number,line_number",).fetchall()

        # 清空表格
        connection.execute("DELETE FROM document_fts")

        # 输入所有数据
        for record in records:
            connection.execute("INSERT into document_fts (file_path,page_number,line_number,content) VALUES (?,?,?,?)",(record[0],record[1],record[2],record[3]))
        connection.commit()

    except sqlite3.Error as error:
        connection.rollback()
        raise error

    finally:
        connection.close()


# 调用上面三个函数 
# 1. 直接把文件夹中的所有文件以及子文件中的内容插入到sql库中
# 2. 把插入到sql库document_lines 的内容复制到fts库 document_fts中

# 此函数判断这次插入数据库时，看这次选择的文件夹中有没有已经删除了的文件
def deleted_file_search(discovered_paths,folder_path):

    connection = sqlite3.connect(DB_PATH)
    # 取出数据库中所有的file_path
    # 返回值rows里的数据是一个个元组
    rows = connection.execute("SELECT DISTINCT file_path FROM document_lines ").fetchall()
    connection.close()

    deleted_file_path = []

    for path in rows:
        dB_path = Path(path[0])
        if dB_path.is_absolute():

            #判断是否查询到的文件是否属于我们本次操作的文件夹路径下
            if dB_path.resolve().is_relative_to(folder_path.resolve()):

                # 判断这个数据库中的文件是否在这次操作时还在文件夹路径下
                if not dB_path in discovered_paths:
                    try: 
                        dB_path.stat()
                    except FileNotFoundError as e:
                        deleted_file_path.append(path[0])
                    except PermissionError as e:
                        print(f"\n[无法确认文件状态] {dB_path}\n  原因：{e}\n")
                    except OSError as e:
                        print(f"\n[无法确认文件状态] {dB_path}\n  原因：{e}\n")

    return deleted_file_path


def import_txt_folder():
    # 发现的文件数
    discovered_file_count = 0

    # 成功打开并且搜索的文件数
    successd_file_count = 0

    # 记录失败的文件数
    failed_file_count = 0

    # 记录已经发现的文件
    discovered_paths = []

    folder_path = get_folder_path()
    if folder_path == None:
        return

    try:
        for txt_file in folder_path.rglob("*.txt"):

            if not txt_file.is_file():
                continue

            discovered_file_count += 1
            discovered_paths.append(txt_file.resolve())

            try: 
                txt_lines = read_lines(txt_file)
            except UnicodeDecodeError as error:
                print(f"\n[读取失败] {txt_file}\n  原因：无法按 UTF-8 解码。\n  详情：{error}\n")
                failed_file_count += 1
                continue
            except OSError as error:
                print(f"\n[读取失败] {txt_file}\n  原因：{error}\n")
                failed_file_count += 1
                continue
            
            # 把txt内的内容逐句输入打record中
            # TXT
            #   records = [
            #       (None, 1, "第一行"),
            #       (None, 2, "第二行"),
            #   ]
            records = []
            for txt_line,txt in enumerate(txt_lines,start=1):
                record = [None,txt_line,txt]
                records.append(record)

            
            file_path = str(txt_file)
            try :
                save_file_lines(file_path,records)
            except sqlite3.Error as error:
                print(f"\n[写入失败] {file_path}\n  原因：{error}\n")
                failed_file_count += 1
                continue
            successd_file_count += 1

    except OSError as error:
        print(f"\n[遍历中断] {folder_path}\n  原因：{error}")
        print("本轮导入未完成，全文索引可能不是最新状态。\n")
        return 

    try:
        for pdf_file in folder_path.rglob("*.pdf"):

            if not pdf_file.is_file():
                continue
            discovered_file_count += 1
            discovered_paths.append(pdf_file.resolve())

            # 读取pdf文件的内容
            try: 
                pages = read_pdf_pages(pdf_file)
            except FileNotDecryptedError as e:
                print(f"\n[读取失败] {pdf_file}\n  原因：PDF 需要密码。\n  详情：{e}\n")
                failed_file_count += 1
                continue
            except PdfReadError as e:
                print(f"\n[读取失败] {pdf_file}\n  原因：无法解析 PDF。\n  详情：{e}\n")
                failed_file_count += 1
                continue
            except OSError as e:
                print(f"\n[读取失败] {pdf_file}\n  原因：{e}\n")
                failed_file_count += 1
                continue

            # 验证打开的pdf是否为空
            has_text  = any(page_text.strip() for page_text in pages)
            if not has_text :
                print(f"\n[已跳过] {pdf_file}\n  原因：未提取到文本，可能是空白 PDF 或扫描件。\n")
                failed_file_count += 1
                continue

            # 把pdf内的内容逐页逐句输入打record中
            # PDF
            #   records = [
            #       (1, 1, "第一页的第一行"),
            #       (1, 2, "第一页的第二行"),
            #       (2, 1, "第二页的第一行"),
            #   ]  
            records = []
            for page_number,page_text in enumerate(pages,start=1):
                page = page_text.splitlines()
                for line_number,line in enumerate(page,start = 1):
                    record = [page_number,line_number,line]
                    records.append(record)

            # 把路径变量转换成字符串，这样才可以用于sql库插入
            file_path = str(pdf_file)

            try :
                save_file_lines(file_path,records)
                successd_file_count += 1
            except sqlite3.Error as error:
                print(f"\n[写入失败] {file_path}\n  原因：{error}\n")
                failed_file_count += 1
                continue
            except PermissionError as e:
                print(f"\n[已跳过] {file_path}\n  原因：{e}\n")
            except OSError as e:
                print(f"\n[已跳过] {file_path}\n  原因：{e}\n")

            

    except OSError as error:
        print(f"\n[遍历中断] {folder_path}\n  原因：{error}")
        print("本轮导入未完成，全文索引可能不是最新状态。\n")
        return 

    print("\n" + "-" * 54)
    print("本轮导入统计")
    print("-" * 54)
    if discovered_file_count == 0:
        print("没有发现可导入的 TXT / PDF 文件。")
    else:
        print(f"  发现文件：{discovered_file_count} 个")
        print(f"  成功导入：{successd_file_count} 个")
        print(f"  导入失败：{failed_file_count} 个")
        if successd_file_count == 0:
            print("\n本轮所有文件均导入失败。")

    try:
        fts5_create()
    except sqlite3.Error as error:
        print(f"\n[索引更新失败]\n  原因：{error}")
        print("本次全文索引未更新。\n")
        return

    print("\n全文索引已更新。")

    candidates = deleted_file_search(discovered_paths,folder_path)
    anwser = 'n'
    if candidates:
        print(f"\n待清理文件：{len(candidates)} 个")
        print("以下文件已不存在，可清理其数据库记录：")
        print("-" * 54)
        for file_path in candidates:
            print(f"  {file_path}")
        anwser = input("\n是否清理以上记录？[y/N]：").strip().lower()
    if anwser == "y":
        # 删除了多少文件
        delete_counter = 0

        # 同时删除path在document_lines 和 document_fts中的记录

        connection = sqlite3.connect(DB_PATH)
        try:
            for file_path in candidates:

                # 查看此时此刻这个文件是否存在，存在就不删了
                try: 
                    Path(file_path).stat()
                    continue
                except FileNotFoundError as e:
                    pass

                connection.execute("DELETE FROM document_lines WHERE file_path = ?",(file_path,))
                connection.execute("DELETE FROM document_fts WHERE file_path = ?",(file_path,))
                delete_counter += 1
            connection.commit()
            
        except sqlite3.Error as error:
            print(f"\n[清理失败] {file_path}\n  原因：{error}")
            print("本次清理已回滚，数据库记录保留。\n")
            connection.rollback()
            delete_counter = 0

        except OSError as error:
            print(f"\n[清理失败] {file_path}\n  原因：{error}")
            print("本次清理已回滚，数据库记录保留。\n")
            connection.rollback()
            delete_counter = 0
        

        finally:
            connection.close()
        if delete_counter != 0:
            print(f"\n清理完成：已移除 {delete_counter} 个文件的数据库记录。\n")



if __name__ == "__main__":
    import_txt_folder()


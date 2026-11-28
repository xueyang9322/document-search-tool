import sqlite3
from pathlib import Path
from config import DB_PATH


# db_search负责查询数据库中是否存在关键词
# 输入的pattern格式为 %keyword%
def db_search(word):
    pattern = "%" + word + "%"
    results = []
    conn = sqlite3.connect(DB_PATH)
    try:
        rows = conn.execute(
            "SELECT file_path,page_number, line_number, content FROM document_lines WHERE content LIKE ? ORDER BY file_path, page_number,line_number",
            (pattern,)
        ).fetchall()
    except sqlite3.Error as error:
        raise error
    finally:
        conn.close()    

    if not rows:
        print("\n未找到匹配内容。\n")
    
    print(f"\n搜索结果（LIKE）：{len(rows)} 条匹配")
    print("-" * 54)
    for row in rows:
        result ={
            "file_path": row[0],
            "page_number": row[1],
            "line_number": row[2],
            "content": row[3]
        }
        results.append(result)

    return results

# 返回值是一个列表，里面都是字典
def db_fts_search(word):
    results = []
    connection = sqlite3.connect(DB_PATH)

    try:
        rows = connection.execute(
                "SELECT file_path,page_number, line_number, content FROM document_fts WHERE document_fts MATCH  ? ORDER BY file_path, page_number,line_number",
                (word,)
            ).fetchall()
    except sqlite3.Error as error:
        raise error
    finally:
        connection.close()

    if not rows:
        print("\n未找到匹配内容。\n")

    print(f"\n搜索结果（MATCH）：{len(rows)} 条匹配")
    print("-" * 54)
    for row in rows:
        result ={
            "file_path": row[0],
            "page_number": row[1],
            "line_number": row[2],
            "content": row[3]
        }
        results.append(result)

    return results

def display_db_results(results):
    for result in results:
        print(f"文件：{result["file_path"]}")
        if result["page_number"] == None:
            print(f"位置：第 {result["line_number"]} 行（TXT）")
        else:
            print(f"位置：第 {result["page_number"]} 页，第 {result["line_number"]} 行（PDF）")
        print(f"内容：{result["content"]}")
        print("-" * 54)

def search():
    results = []
    print("\n" + "=" * 54)
    print("搜索数据库")
    print("=" * 54)
    word = input("请输入关键词：").strip().lower()
    if word == "":
        print("\n关键词不能为空，本轮搜索已结束。\n")
        return
    search_weise = input("搜索方式 [LIKE/MATCH]：").lower().strip()
    if search_weise == "like":
        try:
            results = db_search(word)
            anwser = input("搜索完成，是否打印查询结果？")
            if anwser == 'y':
                display_db_results(results)
            return results
        except sqlite3.Error as error:
            print(f"\n[搜索失败]\n  原因：{error}\n")
    elif search_weise == "match":
        try:
            results = db_fts_search(word)
            anwser = input("搜索完成，是否打印查询结果？")
            if anwser == 'y':
                display_db_results(results)
            return results
        except sqlite3.Error as error:
            print(f"\n[搜索失败]\n  原因：{error}\n")
    else:
        print("\n搜索方式无效，请输入 LIKE 或 MATCH。本轮搜索已结束。\n")
        return results
    
if __name__ == "__main__":
    while True:
        search()
        anwser = input("\n是否继续搜索？[y/N]：").strip().lower()
        if anwser != "y":
            break

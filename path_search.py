from pypdf          import PdfReader
from pathlib        import Path
from search_lines   import search_lines
from file_reader    import read_lines
from pdf_reader     import read_pdf_pages
from pypdf.errors   import PdfReadError
from pypdf.errors   import FileNotDecryptedError
import json     

def display_results(file,lines,result):
    if len(result) >= 1:
        print(f"\n[找到匹配] {file}")
        print("-" * 54)
        for i in result:
            print(f"  第 {i+1} 行：{lines[i]}")
        print()
    else:
        print(f"\n[无匹配] {file}\n")

def search():
    # 发现的文件数
    discovered_file_count = 0

    # 成功打开并且搜索的文件数
    successd_file_count = 0

    # 记录打开失败的文件数
    failed_file_count = 0

    # 找到的包含关键词的文件数
    matched_file_count = 0

    # 找到的包含关键词的行数
    matched_line_count = 0

    # 用json格式统一保存所有搜索结果
    result_json = []
    
    # 输入搜索文件夹路径
    print("\n" + "=" * 54)
    print("直接搜索文档")
    print("=" * 54)
    search_path = input("请输入文件夹路径（留空使用当前工作目录）：")
    search_path = search_path.strip()

    # 输入路径是否为空：使用终端当前工作目录
    # 输入路径不为空，则打开输入路径的文件夹
    if search_path == "":
        folder = Path(".")
    else:
        folder = Path(search_path)
    print(f"\n所选文件夹：{folder}")

    # 检查路径是否存在
    if not folder.exists():
        print("\n[路径无效] 该路径不存在。\n")
        return

    # 判断打开的路径是否是文件夹
    if not folder.is_dir():
        print("\n[路径无效] 请选择文件夹，不能选择单个文件。\n")
        return

    # 输入关键词
    word = input("请输入关键词：")
    word = word.strip()
    if word == '':
        print("\n关键词不能为空，本轮搜索已结束。\n")
        return

    try:
        # 打开所有子文件，以及子文件夹下的文件
        for file in folder.rglob("*.txt"):

            # 检查是不是文件，因为也有可能只是.txt结尾的文件夹
            if not file.is_file():
                continue
            discovered_file_count += 1

            try: 
                lines = read_lines(file)
            except UnicodeDecodeError as e:
                print(f"\n[读取失败] {file}\n  原因：无法按 UTF-8 解码。\n  详情：{e}\n")
                failed_file_count += 1
                continue
            except OSError as e:
                print(f"\n[读取失败] {file}\n  原因：{e}\n")
                failed_file_count += 1
                continue

            result = search_lines(lines,word)

            successd_file_count += 1
            matched_line_count += len(result)
            if len(result) >= 1:
                matched_file_count += 1

            display_results(file,lines,result)

            for i in result:
                record = {
                    "file": str(file),
                    "file_type": "txt",
                    "line_number": i+1,
                    "text": lines[i],
                    "keyword": word
                }
                result_json.append(record)

    except OSError as e:
        print(f"\n[遍历中断] {folder}\n  原因：{e}\n本轮搜索未完成。\n")
        return
    
    try:
        for file in folder.rglob("*.pdf"):    

            # 检查是不是文件，因为也有可能只是.pdf结尾的文件夹
            if not file.is_file():
                continue
            discovered_file_count += 1
            pdf_has_match = False

            # 遍历文件并且查询
            try:
                pages = read_pdf_pages(file)

            except FileNotDecryptedError as e:
                print(f"\n[读取失败] {file}\n  原因：PDF 需要密码。\n  详情：{e}\n")
                failed_file_count += 1
                continue

            except PdfReadError as e:
                print(f"\n[读取失败] {file}\n  原因：无法解析 PDF。\n  详情：{e}\n")
                failed_file_count += 1
                continue

            except OSError as e:
                print(f"\n[读取失败] {file}\n  原因：{e}\n")
                failed_file_count += 1
                continue

            # 判断pdf中是否提取到了文本 has_text = 0 没有 = 1 有
            has_text  = any(page_text.strip() for page_text in pages)
            if not has_text :
                print(f"\n[未提取到文本] {file}\n  可能是空白 PDF 或扫描件。\n")
            else:
                for page_number,page_text in enumerate(pages,start=1):
                    page = page_text.splitlines()
                    result = search_lines(page,word)

                    # 打印所找到的
                    if not len(result) == 0:
                        pdf_has_match = True
                        print(f"\nPDF 第 {page_number} 页")
                        display_results(file,page,result)

                    # json
                    for i in result:
                        matched_line_count += 1
                        record = {
                            "file": str(file),
                            "file_type": "pdf",
                            "page_number": page_number,
                            "line_number": i+1,
                            "text": page[i],
                            "keyword": word
                        }
                        result_json.append(record)
                        
            # 没有报错说明成功搜索了这个文件
            successd_file_count += 1

            if pdf_has_match == True:
                matched_file_count += 1
            elif has_text:
                print(f"\n[无匹配] {file}\n  未找到关键词：{word}\n")
    
    except OSError as e:
        print(f"\n[遍历中断] {folder}\n  原因：{e}\n本轮搜索未完成。\n")
        return

    print("\n" + "-" * 54)
    print("本轮搜索统计")
    print("-" * 54)
    if discovered_file_count == 0:
        print("没有发现 TXT / PDF 文件。")
    else:
        print(f"  发现文件：{discovered_file_count} 个")
        print(f"  成功搜索：{successd_file_count} 个")
        print(f"  读取失败：{failed_file_count} 个")
        print(f"  匹配文件：{matched_file_count} 个")
        print(f"  匹配行数：{matched_line_count} 行")
        if successd_file_count == 0:
            print("\n本轮所有文件均读取失败。")

    answer = input("\n是否导出 JSON 文件？[y/N]：").strip().lower()
    if answer == "y":
        try:
            with open("search_results.json", "w", encoding="utf-8") as f:
                json.dump(result_json, f, ensure_ascii=False, indent=2)
            path_json = Path("search_results.json").resolve()
            print(f"\nJSON 导出成功。\n保存位置：{path_json}\n")
        except OSError as e:
            print(f"\n[JSON 导出失败]\n  原因：{e}\n")


if __name__ == "__main__":
    while True:
        search()
        answer = input("\n是否继续搜索？[y/N]：").strip().lower()
        if not answer == "y":
            break







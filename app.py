from pathlib        import Path
import sql_insert
import path_search
import sql_search


def main():
    while 1:
        print("\n" + "=" * 54)
        print("文档搜索工具 · 主菜单")
        print("=" * 54)
        print("  1. 导入或更新文档")
        print("  2. 搜索数据库")
        print("  3. 直接搜索文件")
        print("  0. 退出")
        print("-" * 54)
        anwser = input("请选择 [0/1/2]：").strip()
        results = []
        if anwser == '0':
            print("\n程序已退出。\n")
            break
        elif anwser == '1':
            sql_insert.import_txt_folder()
        elif anwser == '2':
            results = sql_search.search()
        elif anwser == '3':
            path_search.search()
        else:
            print("\n输入无效，请输入 0、1 或 2。")

if __name__ == "__main__":
    main()

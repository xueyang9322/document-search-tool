# 1. 打开指定路径的文件
# 2. 以utf-8的格式读取这个文件
# 3. 以换行符号分割lines成一个列表文件line
# 4. 返回这个列表lines

def read_lines(file_path):
    with open(file_path,"r",encoding = "utf-8") as f:
        read_data = f.read()
    lines = read_data.splitlines()
    return lines
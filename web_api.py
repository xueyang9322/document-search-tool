from fastapi           import  FastAPI
from fastapi           import  HTTPException
from pydantic          import  BaseModel
from pathlib           import  Path
from fastapi.responses import  FileResponse
import sql_search
import sqlite3


app = FastAPI()

# mode =: str = "match" 表示mode没有输入值的时候的取值
@app.get("/search")
def search_documents(q:str,mode:str="match"):
    q = q.strip().lower()
    mode = mode.strip().lower()
    if not q == "":
        if mode == "match":
            try:
                results = sql_search.db_fts_search(q)
            except sqlite3.Error as error:
                print(type(error).__name__)  # 具体异常类型
                print(str(error))
                if  "fts5: syntax error" in str(error):
                    #SQLite 抛出的是 Python 异常；Web 接口负责把它转换成 HTTP 状态码和 JSON
                    raise HTTPException(status_code=400, detail = str(error))
                else:
                    raise HTTPException(status_code=500, detail = "数据库查询失败")
            
        elif mode == "like":
            try:
                results = sql_search.db_search(q)
            except sqlite3.Error as error:
                raise HTTPException(status_code=500, detail = "数据库查询失败")
        
        else:
            #抛出错误
            print("请输入有效的关键词！Mode or Like\n\r")
            raise HTTPException(status_code=400, detail = "搜索方式只能是MATCH或者Like")
    
    else:
        raise HTTPException(status_code=400, detail="搜索关键词不能为空")

    return {
        "q":q,
        "mode":mode,
        "total":len(results),
        "results":results
        }

# 用FileResponse返回html文件，它把指定文件的内容作为 HTTP 响应发送给浏览器。浏览器收到 HTML，就会显示页面
@app.get("/")
def show_homepage():
    html_path = Path(__file__).resolve().parent / "web" / "index.html"
    return FileResponse(html_path)
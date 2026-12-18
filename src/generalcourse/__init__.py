import requests
from bs4 import BeautifulSoup
import base64
import re
from dataclasses import dataclass
from typing import Optional

@dataclass
class Course:
    select_arg: Optional[str]
    semester: str
    seq_no: str
    name: str
    remaining: str
    credit: str
    teacher: str
    time: str
    category: str
    description: str
    classroom: str

class GeneralCourse:
    def __init__(self):
        self.session = requests.Session()
        self.username = ""  # 账号
        self.password = ""  # 密码
        self.coursetime = ""    # 课程时间，如星期二
        self.coursetype = ""    # 课程类别，如艺术素养类

    def login(self):
        infourl = "http://sso.cczu.edu.cn/sso/login?service=http%3a%2f%2fjwxk.cczu.edu.cn%2floginN.aspx"
        taginfo = self.session.get(infourl).text
        # print(taginfo)
        
        soup = BeautifulSoup(taginfo,"html.parser")
        lt = soup.find("input", {"name": "lt"})["value"]
        execution = soup.find("input", {"name": "execution"})["value"]
        eventId = soup.find("input", {"name": "_eventId"})["value"]
        password_b64 = base64.b64encode(self.password.encode("utf-8")).decode("utf-8")
        form_data = {
            "username": self.username,
            "password": password_b64,
            "lt": lt,
            "execution": execution,
            "_eventId": eventId,
        }
        
        loginurl = "http://sso.cczu.edu.cn/sso/login;jsessionid=94D9FE96CB2B67622E85833BB2025A9F?service=http%3a%2f%2fjwxk.cczu.edu.cn%2floginN.aspx"
        loginfo = self.session.post(loginurl,data=form_data).text
        print("登陆成功")

    def extract_field(self,raw, name):
        marker = f"|hiddenField|{name}|"
        idx = raw.find(marker)
        if idx == -1:
            return None
        start = idx + len(marker)
        end = raw.find("|", start)
        if end == -1:
            end = len(raw)
        return raw[start:end]

    def check(self):
        checkurl = "http://jwxk.cczu.edu.cn/web_xsxk/ggxx_xsxk_sql_new.aspx?dm=0003-001&mc=%E9%80%9A%E8%AF%86%E6%95%99%E8%82%B2%E9%80%89%E4%BF%AE%E8%AF%BE"
        checkinfo = self.session.get(checkurl).text
        soup = BeautifulSoup(checkinfo,"html.parser")
        VIEWSTATE = soup.find("input",{"id":"__VIEWSTATE"})["value"]
        VIEWSTATEGENERATOR = soup.find("input",{"id":"__VIEWSTATEGENERATOR"})["value"]
        courses = []
        for tr in soup.find_all("tr", class_="dg1-item"):
            tds = tr.find_all("td")
            if len(tds) < 11:
                continue

            btn = tds[0].find("input", {"type": "button"})
            onclick = btn.get("onclick", "") if btn else ""
            m = re.search(r"__doPostBack\('GVgxkbk','(Select\$\d+)'\)", onclick)
            select_arg = m.group(1) if m else None

            courses.append(Course(
                select_arg=select_arg,
                semester=tds[1].get_text(strip=True),
                seq_no=tds[2].get_text(strip=True),
                name=tds[3].get_text(strip=True),
                remaining=tds[4].get_text(strip=True),
                credit=tds[5].get_text(strip=True),
                teacher=tds[6].get_text(strip=True),
                time=tds[7].get_text(strip=True),
                category=tds[8].get_text(strip=True),
                description=tds[9].get_text(strip=True),
                classroom=tds[10].get_text(strip=True),
            ))

        # 这里是过滤结果的方法，可根据需要自行调整
        art_courses = [
                c for c in courses
                if self.coursetype in c.category
                and self.coursetime in c.time
                and c.remaining != "0"
            ]

        content = " "
        while("选课成功" not in content):
            if not art_courses: 
                print("无满足此条件的课程")
                break
            for c in art_courses:
                print(f"{c.seq_no}, {c.name}, {c.remaining}, {c.teacher}, {c.time}, {c.select_arg}")

                pickurl = "http://jwxk.cczu.edu.cn/web_xsxk/ggxx_xsxk_sql_new.aspx?dm=0003-001&mc=%u901a%u8bc6%u6559%u80b2%u9009%u4fee%u8bfe"
                form_data = {
                        "ScriptManager1":"UpdatePanel3|GVgxkbk",
                        "__EVENTTARGET":"GVgxkbk",
                        "__EVENTARGUMENT":c.select_arg,
                        "__VIEWSTATE":VIEWSTATE,
                        "__VIEWSTATEGENERATOR":VIEWSTATEGENERATOR,
                        "__VIEWSTATEENCRYPTED":"",
                        "__ASYNCPOST":"true"
                    }
                headers = {
                    "host":"jwxk.cczu.edu.cn",
                    "origin":"http://jwxk.cczu.edu.cn",
                    "proxy-connection":"keep-alive",
                    "referer":"http://jwxk.cczu.edu.cn/web_xsxk/ggxx_xsxk_sql_new.aspx?dm=0003-001&mc=%E9%80%9A%E8%AF%86%E6%95%99%E8%82%B2%E9%80%89%E4%BF%AE%E8%AF%BE",
                    "user-agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/153.0.0.0 Safari/537.36",
                    "x-microsoftajax":"Delta=true",
                    "x-requested-with":"XMLHttpRequest"
                }
                result = self.session.post(pickurl,data = form_data,headers=headers).text
                m = re.search(r"alert\((.*?)\)", result, re.S)
                content = m.group(1).strip().strip("'\"") if m else None
                print(content)
                if("选课成功" in content):
                    print(f"成功选到{c.name}")
                    break
                # 拿到新的__VIEWSTATE和__VIEWSTATEGENERATOR
                VIEWSTATE = self.extract_field(result,"__VIEWSTATE")
                VIEWSTATEGENERATOR = self.extract_field(result,"__VIEWSTATEGENERATOR")

def main():
    a = GeneralCourse()
    a.login()
    a.check()
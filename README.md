# General-Course-Grabber
循环提交所选类别课程直到选课成功
## 使用方法
1. 克隆本仓库
2. 获取相同配置环境
```bash
uv sync
```
3. 填写自己的配置信息
```python
def __init__(self):
        self.session = requests.Session()
        self.username = ""  # 账号
        self.password = ""  # 密码
        self.coursetime = ""    # 课程时间，如星期二
        self.coursetype = ""    # 课程类别，如艺术素养类
```
4. 启动
```bash
cd generalcourse
uv run generalcourse
```
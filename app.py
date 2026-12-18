import os
from urllib.parse import urlparse, unquote
from functools import wraps
from flask import Flask,render_template,request,redirect,url_for,session,flash
import mysql.connector
from werkzeug.security import check_password_hash
from mysql.connector import Error
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "development-only-change-me")


def db():
    """Connect to MySQL using DATABASE_URL or separate DB_* environment variables."""
    database_url = os.getenv("DATABASE_URL") or os.getenv("MYSQL_URL")
    if database_url:
        parsed = urlparse(database_url)
        return mysql.connector.connect(
            host=parsed.hostname,
            port=parsed.port or 3306,
            user=unquote(parsed.username or ""),
            password=unquote(parsed.password or ""),
            database=(parsed.path or "/").lstrip("/"),
            connection_timeout=15,
        )
    return mysql.connector.connect(
        host=os.getenv("DB_HOST") or os.getenv("MYSQLHOST") or "127.0.0.1",
        port=int(os.getenv("DB_PORT") or os.getenv("MYSQLPORT") or "3306"),
        user=os.getenv("DB_USER") or os.getenv("MYSQLUSER") or "transneft_app",
        password=os.getenv("DB_PASSWORD") or os.getenv("MYSQLPASSWORD") or "",
        database=os.getenv("DB_NAME") or os.getenv("MYSQLDATABASE") or "transneft_prikamye",
        connection_timeout=15,
    )
def q(sql,args=(),one=False):
 c=db(); cur=c.cursor(dictionary=True); cur.execute(sql,args); x=cur.fetchone() if one else cur.fetchall(); cur.close(); c.close(); return x
def ex(sql,args=()):
 c=db(); cur=c.cursor(); cur.execute(sql,args); c.commit(); cur.close(); c.close()
def auth(f):
 @wraps(f)
 def w(*a,**k):
  if not session.get("uid"): return redirect(url_for("login"))
  return f(*a,**k)
 return w

def roles_required(*allowed_roles):
    """Allow access only to users whose role is listed in allowed_roles."""
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            if not session.get("uid"):
                return redirect(url_for("login"))
            if session.get("role") not in allowed_roles:
                return "У вас нет прав для выполнения этого действия", 403
            return f(*args, **kwargs)
        return wrapper
    return decorator
@app.route("/login",methods=["GET","POST"])
def login():
 if request.method=="POST":
  u=q("SELECT u.*,r.role_name FROM users u JOIN roles r ON r.role_id=u.role_id WHERE username=%s AND is_active=1",(request.form["username"],),True)
  if u and check_password_hash(u["password_hash"],request.form["password"]):
   session.update(uid=u["user_id"],username=u["username"],role=u["role_name"]); return redirect("/")
  flash("Неверный логин или пароль","danger")
 return render_template("login.html")
@app.route("/logout")
def logout(): session.clear(); return redirect("/login")
@app.route("/")
@roles_required("Администратор", "Оператор", "Просмотр")
def home():
 stats=[q("SELECT COUNT(*) n FROM departments",one=True)["n"],q("SELECT COUNT(*) n FROM employees WHERE is_active=1",one=True)["n"],q("SELECT COUNT(*) n FROM documents",one=True)["n"],q("SELECT COUNT(*) n FROM documents WHERE status='В работе'",one=True)["n"]]
 latest=q("SELECT registration_number,title,status,document_date FROM documents ORDER BY created_at DESC LIMIT 10")
 return render_template("home.html",stats=stats,latest=latest)
@app.route("/departments",methods=["GET","POST"])
@roles_required("Администратор", "Оператор", "Просмотр")
def departments():
 if request.method=="POST":
  if session.get("role") not in ("Администратор", "Оператор"):
   return "У вас нет прав для выполнения этого действия", 403
  ex("INSERT INTO departments(name,description) VALUES(%s,%s)",(request.form["name"],request.form.get("description",""))); flash("Отдел добавлен","success"); return redirect("/departments")
 rows=q("SELECT * FROM departments ORDER BY department_id")
 return render_template("departments.html",rows=rows)
@app.route("/departments/<int:i>/edit",methods=["GET","POST"])
@roles_required("Администратор", "Оператор")
def dept_edit(i):
 r=q("SELECT * FROM departments WHERE department_id=%s",(i,),True)
 if not r:return "Не найдено",404
 if request.method=="POST":
  ex("UPDATE departments SET name=%s,description=%s WHERE department_id=%s",(request.form["name"],request.form.get("description",""),i)); return redirect("/departments")
 return render_template("edit.html",kind="department",r=r)
@app.route("/departments/<int:i>/delete",methods=["POST"])
@roles_required("Администратор",)
def dept_delete(i):
 try: ex("DELETE FROM departments WHERE department_id=%s",(i,)); flash("Отдел удалён","success")
 except Error: flash("Нельзя удалить отдел: есть связанные записи","warning")
 return redirect("/departments")
@app.route("/employees",methods=["GET","POST"])
@roles_required("Администратор", "Оператор", "Просмотр")
def employees():
 if request.method=="POST":
  if session.get("role") not in ("Администратор", "Оператор"):
   return "У вас нет прав для выполнения этого действия", 403
  ex("INSERT INTO employees(department_id,position_id,last_name,first_name,middle_name,email,phone,hire_date) VALUES(%s,%s,%s,%s,%s,%s,%s,NULLIF(%s,''))",(request.form["department_id"],request.form["position_id"],request.form["last_name"],request.form["first_name"],request.form.get("middle_name",""),request.form.get("email") or None,request.form.get("phone",""),request.form.get("hire_date",""))); flash("Сотрудник добавлен","success"); return redirect("/employees")
 rows=q("SELECT e.*,d.name dept,p.title pos FROM employees e JOIN departments d ON d.department_id=e.department_id JOIN positions p ON p.position_id=e.position_id WHERE e.is_active=1 ORDER BY e.employee_id")
 return render_template("employees.html",rows=rows,deps=q("SELECT * FROM departments"),positions=q("SELECT * FROM positions"))
@app.route("/employees/<int:i>/edit",methods=["GET","POST"])
@roles_required("Администратор", "Оператор")
def emp_edit(i):
 r=q("SELECT * FROM employees WHERE employee_id=%s",(i,),True)
 if not r:return "Не найдено",404
 if request.method=="POST":
  ex("UPDATE employees SET department_id=%s,position_id=%s,last_name=%s,first_name=%s,middle_name=%s,email=%s,phone=%s,is_active=%s WHERE employee_id=%s",(request.form["department_id"],request.form["position_id"],request.form["last_name"],request.form["first_name"],request.form.get("middle_name",""),request.form.get("email") or None,request.form.get("phone",""),1 if request.form.get("is_active") else 0,i)); return redirect("/employees")
 return render_template("edit.html",kind="employee",r=r,deps=q("SELECT * FROM departments"),positions=q("SELECT * FROM positions"))
@app.route("/employees/<int:i>/delete",methods=["POST"])
@roles_required("Администратор",)
def emp_del(i): ex("UPDATE employees SET is_active=0 WHERE employee_id=%s",(i,)); return redirect("/employees")
@app.route("/documents",methods=["GET","POST"])
@roles_required("Администратор", "Оператор", "Просмотр")
def documents():
 if request.method=="POST":
  if session.get("role") not in ("Администратор", "Оператор"):
   return "У вас нет прав для выполнения этого действия", 403
  ex("""INSERT INTO documents(registration_number,title,document_type,category_id,sender,recipient_id,responsible_employee_id,document_date,due_date,status,description,created_by)
  VALUES(%s,%s,%s,%s,%s,%s,%s,%s,NULLIF(%s,''),%s,%s,%s)""",(request.form["registration_number"],request.form["title"],request.form["document_type"],request.form["category_id"],request.form.get("sender",""),request.form.get("recipient_id") or None,request.form.get("responsible_employee_id") or None,request.form["document_date"],request.form.get("due_date",""),request.form["status"],request.form.get("description",""),session["uid"])); flash("Документ зарегистрирован","success"); return redirect("/documents")
 rows=q("""SELECT d.*,c.category_name,CONCAT(e.last_name,' ',e.first_name) responsible FROM documents d JOIN categories c ON c.category_id=d.category_id LEFT JOIN employees e ON e.employee_id=d.responsible_employee_id ORDER BY d.document_date DESC""")
 return render_template("documents.html",rows=rows,cats=q("SELECT * FROM categories"),emps=q("SELECT * FROM employees WHERE is_active=1"))
@app.route("/documents/<int:i>/edit",methods=["GET","POST"])
@roles_required("Администратор", "Оператор")
def doc_edit(i):
 r=q("SELECT * FROM documents WHERE document_id=%s",(i,),True)
 if not r:return "Не найдено",404
 if request.method=="POST":
  ex("UPDATE documents SET registration_number=%s,title=%s,document_type=%s,category_id=%s,status=%s,description=%s,due_date=NULLIF(%s,'') WHERE document_id=%s",(request.form["registration_number"],request.form["title"],request.form["document_type"],request.form["category_id"],request.form["status"],request.form.get("description",""),request.form.get("due_date",""),i)); return redirect("/documents")
 return render_template("edit.html",kind="document",r=r,cats=q("SELECT * FROM categories"))
@app.route("/documents/<int:i>/delete",methods=["POST"])
@roles_required("Администратор",)
def doc_del(i): ex("DELETE FROM documents WHERE document_id=%s",(i,)); return redirect("/documents")
@app.route("/history")
@roles_required("Администратор", "Оператор", "Просмотр")
def history():
 rows=q("SELECT h.*,d.registration_number FROM document_history h JOIN documents d ON d.document_id=h.document_id ORDER BY changed_at DESC")
 return render_template("history.html",rows=rows)
@app.errorhandler(Error)
def sql_error(e): return render_template("error.html",error=str(e)),500
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=False)

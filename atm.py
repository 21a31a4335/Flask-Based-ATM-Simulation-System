from flask import Flask,render_template,request,redirect,url_for,session
import mysql.connector
import re
from datetime import timedelta
atm_obj=Flask("__name__")
# if we want the session data to last for a few minutes or hours
atm_obj.permanent_session_lifetime=timedelta(minutes=5)
# a secret key for session is importent for using session
atm_obj.secret_key="my secret key"
db_connector=mysql.connector.connect(host="localhost",user="root",password="Give database password",database="atm")
crsr=db_connector.cursor()
@atm_obj.route("/")
def home():
    if "Username" in session:
        return redirect(url_for("welcome"))
    elif "account_number" in session:
        return redirect(url_for("pin"))
    return render_template("home.html")
@atm_obj.route("/account_details",methods=['GET','POST'])
def account():
    if session:
        return redirect(url_for("home"))
    if request.method=="POST":
        # getting from form
        account_number=request.form["account_number"]
        pattern=r"^\d{4}\s\d{4}\s\d{4}$"
        if not re.match(pattern,account_number):
            return render_template("account.html",info="*please enter valid account number")
        else:
            crsr.execute('''select account_number,PIN from user_data where account_number=%s;''',(account_number,))
            data=crsr.fetchone()
            if data:
                # to save the session data in browser cookie for 31 days
                # session.permanent=True
                session['account_number']=data[0]
                session['PIN']=data[1]
                return redirect(url_for("pin"))
            else:
                return render_template("account.html",info="*account number is unidentified")
    return render_template("account.html")
@atm_obj.route("/pin",methods=["GET","POST"])
def pin():
    if "account_number" not in session:
        return redirect(url_for(account))
    if request.method=="POST":
        if request.form["password"]=="password":
            pin=request.form["pin"]
            if int(pin)==session.get("PIN"):
                crsr.execute("""select Username,Balance from user_data where account_number=%s;""",(session.get("account_number"),))
                data=crsr.fetchone()
                session["Username"]=data[0]
                return redirect(url_for("welcome"))
            else:
                return render_template('pin.html',info="enter valid pin")
    return render_template("pin.html")
@atm_obj.route("/welcome")
def welcome():
    if "account_number" not in session:
        return redirect(url_for("account"))
    elif "Username" not in session:
        return redirect(url_for("pin"))
    return render_template("welcome.html",username=session.get("Username"))
@atm_obj.route("/check_balance")
def check_balance():
    if "Username" not in session:
        return redirect(url_for("welcome"))
    elif "account_number" not in session:
        return redirect(url_for("pin"))
    account_number=session.get("account_number")
    crsr.execute("""select balance from user_data where account_number=%s;""",(account_number,))
    data=crsr.fetchone()
    if data:
        return render_template("balance.html",username=session.get("Username"),balance=data[0])
@atm_obj.route("/deposit",methods=["GET","POST"])
def deposit():
    if "Username" not in session:
        return redirect(url_for("welcome"))
    elif "account_number" not in session:
        return redirect(url_for("pin"))
    type="Deposit"
    if request.method=="POST":
        account_number=session.get("account_number")
        deposit_amount=request.form["deposit_amount"]
        crsr.execute("""select Balance from user_data where account_number=%s;""",(account_number,))
        data=crsr.fetchone()
        b_balance=data[0]
        crsr.execute("""update user_data set Balance=Balance+%s where account_number=%s""",(deposit_amount,account_number))
        db_connector.commit()
        crsr.execute("""select Balance from user_data where account_number=%s; """,(account_number,))
        data1=crsr.fetchone()
        crsr.execute("""insert into transactions(account_number,transaction,transaction_amount,before_balance,after_balance) values(%s,%s,%s,%s,%s);""",(account_number,type,deposit_amount,b_balance,data1[0]))
        db_connector.commit()
        return redirect(url_for("deposit_success"))
    return render_template("deposit.html")
@atm_obj.route("/deposit_success")
def deposit_success():
    if "account_number" not in session:
        return redirect(url_for("account_number"))
    elif "Username" not in session:
        return redirect(url_for("pin"))
    account_number=session.get("account_number")
    crsr.execute("""select Balance from user_data where account_number=%s; """,(account_number,))
    data=crsr.fetchone()
    return render_template("deposit_notification.html",username=session.get("Username"),balance=data[0])  
@atm_obj.route("/withdraw",methods=['GET',"POST"])
def withdraw():
    if "Username" not in session:
        return redirect(url_for("welcome"))
    elif "account_number" not in session:
        return redirect(url_for("pin"))
    account_number=session.get("account_number")
    crsr.execute("""select PIN,Balance from user_data where account_number=%s""",(account_number,))
    data=crsr.fetchone()
    if request.method=="POST":
        w_pin=request.form["w_pin"]
        if int(w_pin)==int(data[0]):
            return redirect(url_for("withdrawal"))
        else:
            return render_template("w_pin.html",info="Enter correct pin")
    return render_template("w_pin.html")
@atm_obj.route("/withdrawal",methods=["GET","POST"])
def withdrawal():
    if "Username" not in session:
        return redirect(url_for("welcome"))
    elif "account_number" not in session:
        return redirect(url_for("pin"))
    type="Withdraw"
    account_number=session.get("account_number")
    crsr.execute("""select PIN,Balance from user_data where account_number=%s""",(account_number,))
    data=crsr.fetchone()
    if request.method=="POST" and request.form["w_form"]=="w_form":
        withdraw_amount=request.form["withdraw_amount"]
        if float(withdraw_amount)>float(data[1]):
            return render_template("withdraw_amount.html",info="Insufficient Balance")
        else:
            crsr.execute("""select Balance from user_data where account_number=%s;""",(account_number,))
            b_amount=crsr.fetchone()
            b_balance=b_amount[0]
            crsr.execute("""update user_data set Balance=Balance-%s where account_number=%s""",(withdraw_amount,account_number))
            db_connector.commit()
            crsr.execute("""select Balance as Updated_Balance from user_data where account_number=%s""",(account_number,))
            data=crsr.fetchone()
            session["w_amount"]=withdraw_amount
            session["balance"]=data[0]
            crsr.execute("""insert into transactions(account_number,transaction,transaction_amount,before_balance,after_balance) values(%s,%s,%s,%s,%s);""",(account_number,type,withdraw_amount,b_balance,data[0]))
            db_connector.commit()
            return redirect(url_for("withdraw_success"))
    return render_template("withdraw_amount.html")
@atm_obj.route("/withdraw_success")
def withdraw_success():
    if "account_number" not in session:
        return redirect(url_for("account_number"))
    elif "Username" not in session:
        return redirect(url_for("pin"))
    return render_template("withdraw_notification.html",username=session.get("Username"),w_amount=session.get("w_amount"),balance=session.get("balance"))
@atm_obj.route("/change_pin",methods=["GET","POST"])
def change_pin():
    if "Username" not in session:
        return redirect(url_for("welcome"))
    elif "account_number" not in session:
        return redirect(url_for("pin"))
    account_number=session.get("account_number")
    crsr.execute("""select PIN from user_data where account_number=%s""",(account_number,))
    data=crsr.fetchone()
    if request.method=="POST":
        if request.form["c_pin"]=="c_pin":
            check_pin=request.form["check_pin"]
            if int(check_pin)==data[0]:
                return render_template("updated_pin.html")
            else:
                return render_template("update_pin.html",info="Enter correct pin")
    return render_template("update_pin.html")
@atm_obj.route("/change_pin2",methods=["GET","POST"])
def change_pin2():
    if "Username" not in session:
        return redirect(url_for("welcome"))
    elif "account_number" not in session:
        return redirect(url_for("pin"))
    account_number=session.get("account_number")
    if request.form["u_pin"]=="u_pin":
        new_pin=request.form["new_pin"]
        new_pin_check=request.form["new_pin_check"]
        if new_pin==new_pin_check:
            crsr.execute('''update user_data set PIN=%s where account_number=%s;''',(new_pin,account_number))
            db_connector.commit()
            session.clear()
            return render_template("account.html",info="Pin successfully updated,please login again")
        else:
           return render_template("updated_pin.html",info="Enter correct pin")
@atm_obj.route("/bank_statement")
def back_statement():
    if "Username" not in session:
        return redirect(url_for("welcome"))
    elif "account_number" not in session:
        return redirect(url_for("pin"))
    account_number=session.get("account_number")
    crsr.execute('''select * from transactions where account_number=%s;''',(account_number,))
    data=crsr.fetchall()
    crsr.execute('''select sum(before_balance),sum(after_balance) from transactions where account_number=%s;''',(account_number,))
    balance=crsr.fetchone()
    sum_before_balance=balance[0]
    sum_after_balance=balance[1]
    return render_template("bank_statement.html",username=session.get("Username"),data=data,sum_before_balance=sum_before_balance,sum_after_balance=sum_after_balance,account_number="XXXX XXXX"+str(account_number)[-4:])
@atm_obj.route("/logout")
def logout():
    if "Username" not in session:
        return render_template(url_for("account"))
    session.clear()
    return redirect(url_for("home"))
if __name__=="__main__":
    atm_obj.run(debug=True,port=5003)
import flet as ft
import sqlite3
from Components.Text import Txt
from Components.Button import Button
from Components.Input import Input
from email.message import EmailMessage
import smtplib
import os
import json

DB_FILE = "Password_and_email_info.db"
conn = sqlite3.connect(DB_FILE)

cursor=conn.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS "Pass_Email_Info" (
        "id"	INTEGER,
        "App_name"	TEXT,
        "Email"	TEXT,
        "Password"	TEXT,
        PRIMARY KEY("id" AUTOINCREMENT)
    );
""")

USER_FILE = "user_info.json"

output=None

async def main(page:ft.Page):
    global output
    page.theme_mode=ft.ThemeMode.SYSTEM

    if os.path.exists(USER_FILE) and os.path.getsize(USER_FILE)>0:
        page.route='/security'

    else:
        page.route='/register'

    app_name=Input(label="The App's name", w=140, bor_col='orange', bg='black')
    email=Input(label="Login ID/Email", w=360, bor_col='orange', bg='black')
    Pass=Input(label="Password", w=140, bor_col='orange', bg='black')

    new_pin=Input(label='Enter a new PIN', bor_col='orange', bor_rad=45, w=360)

    database_table=ft.DataTable(
        columns=[
            ft.DataColumn('App Name'),
            ft.DataColumn('Email/Phone Number'),
            ft.DataColumn('Password')
        ],
        rows=[],
        heading_row_color='red',
        data_row_color='blue',
    )

    def Add_to_Database(e):
        if app_name.value and Pass.value and email.value:
            cursor.execute("INSERT INTO Pass_Email_Info (App_name, Email, Password) VALUES (?, ?, ?)", (app_name.value, email.value, Pass.value))
            conn.commit()

        database_table.rows.clear()

        cursor.execute("SELECT App_name, Email, Password FROM Pass_Email_Info")
        rows=cursor.fetchall()

        for row in rows:
            database_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(Txt(row[0])), 
                        ft.DataCell(Txt(row[1])), 
                        ft.DataCell(Txt(row[2]))
                    ]
                )
            )

        page.update()    


    async def Go_Security():
        page.route='/security'
        await route_change(None)

    async def Go_Home():
        page.route='/'
        await route_change(None)

    output=Txt(size=40)

    async def Send_Whatsapp():
        with open("user_info.json", 'r') as user:
            user_data=json.load(user)

        if user_data['phone']:
            phone=user_data['phone'].removeprefix('+').removeprefix(' ').removeprefix('-')
            await page.launch_url(
            f"whatsapp://send?phone={phone}&text=Your PIN is {user_data['PIN']}"
        )
            
    async def Send_Email():
        try:
            with open("user_info.json", "r") as user:
                user_data = json.load(user)

            if user_data["email"]:
                msg = EmailMessage()
                msg["Subject"] = "Your PIN"
                msg["From"] = "y.w.younes013@gmail.com"
                msg["To"] = user_data["email"]
                msg.set_content(f"Your PIN is {user_data['PIN']}")

                with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
                    smtp.login(
                        "y.w.younes013@gmail.com",
                        "vuit ewaz wljc urzp"
                    )
                    smtp.send_message(msg)

                print("Email sent successfully")

        except Exception as e:
            print("Email Not sent:", e)

    async def Check_Option(e):
        if e.control.value=='whatsapp':
            await Send_Whatsapp()

        elif e.control.value=='email':
            await Send_Email()  

    radio_buttons=ft.RadioGroup(
        content=ft.Column([
            ft.Radio(label='Use Phone Number', value='whatsapp'),
            ft.Radio(label='Use Email', value='email')
        ]),
        on_change=Check_Option,
        visible=True
    )               

    dlg=ft.AlertDialog(
        title=Txt("Select One", size=45, text_pos=ft.TextAlign.CENTER),
        content=ft.Container(
            content=ft.Column(
                [
                    #Button('Confirm Using whatsapp', w=250, click=Send_Whatsapp),
                    radio_buttons
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=30
            ),
            width=300,
            height=300
        )
    )

    def open_popup(e):
        dlg.open=True
        page.update()
    
    page.overlay.append(dlg)

    async def Allow(e):
        global output
        with open("user_info.json", 'r') as user:
            user_data=json.load(user)

        if PIN.value == user_data['PIN']:
            output.value="The PIN is correct."
            output.color='green'

            await Go_Home()
            
        else:
            output.value="The PIN is wrong."
            output.color='red'
            page.update()

    PIN=Input(label="PIN", w=360, bor_col='orange', bg='black')   
    submit_pin=Button('Submit', bg='blue', click=Allow)

    security_page = ft.Container(
        content=ft.Column(
            [
                Txt("Security Check", size=50, color="black"),
                PIN, 
                submit_pin,
                output,
                Button('Forgot PIN?', click=open_popup, w=200, margin=ft.Margin.only(top=250))
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=35,
            expand=True,
        ),
        bgcolor="white",
        expand=True,
        width=400,
        alignment=ft.Alignment.CENTER,
        border_radius=45,
    )

    async def create_new_pin(e):
        global output
        user_data={
            'username':username.value,
            'email':email_register.value,
            'phone':phonenumber.value,
            'PIN':reg_pin.value
            }
        if reg_pin.value and username.value:
            with open("user_info.json", 'w') as pin:
                json.dump(user_data, pin)

            await Go_Security()    

        else:
            output.value='You forgot to enter your username or PIN.'       

    """create_page=ft.Container(
        content=ft.Column(
            [
                Txt("Create a new PIN", size=40),
                new_pin,
                Button('Save New PIN', icon=ft.Icons.SAVE, click=create_new_pin)
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=20
        ),
        width=400,
        alignment=ft.Alignment.CENTER,
        expand=True,
        bgcolor='white',
        border_radius=45
    )"""


    username=Input(label="Username", bor_col='orange', bor_rad=45, w=360)
    email_register=Input(label="Email", bor_col='orange', bor_rad=45, w=360)
    phonenumber=Input(label="Phone Number", bor_col='orange', bor_rad=45, w=360)
    reg_pin=Input(label='Enter a new PIN', bor_col='orange', bor_rad=45, w=360)

    register_page=ft.Container(
        content=ft.Column(
            [
                Txt("Registeration", size=45, color='black'),
                username,
                email_register,
                phonenumber,
                reg_pin,
                Button('Save New PIN', icon=ft.Icons.SAVE, click=create_new_pin, margin=ft.Margin.only(top=150), w=200, bg='blue', color='white')
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=25
        ),
        alignment=ft.Alignment.CENTER,
        bgcolor='white',
        width=400,
        border_radius=45,
        expand=True
    )

    top_page_content=ft.Container(
        content=ft.Column(
            [
                Txt("Password & Email Saver", size=30, color='black'),
                ft.Row(
                    [app_name, Pass],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    margin=ft.Margin.only(left=20, right=20)
                ),
                email,
                Button("Save", icon=ft.Icons.SAVE, click=Add_to_Database),
                database_table
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=25
        ),
        alignment=ft.Alignment.CENTER,
        bgcolor='white',
        width=470,
        border_radius=45,
        expand=True
    )

    """page.add(
        ft.Container(
            content=top_page_content,
            alignment=ft.Alignment.CENTER,
            expand=True
        )
    )"""

    async def route_change(e):
        page.views.clear()
        if page.route=='/register':
            page.views.append(
                ft.View(
                    route='/register',
                    controls=[
                        ft.Container(
                            content=register_page,
                            expand=True,
                            alignment=ft.Alignment.CENTER
                        )
                    ]
                )
            )

        if page.route=='/security':
            page.views.append(
                ft.View(
                    route='/security',
                    controls=[
                        ft.Container(
                            content=security_page,
                            expand=True,
                            alignment=ft.Alignment.CENTER
                        ),
                    ]
                )
            )

        if page.route=='/':
            page.views.append(
                ft.View(
                    route='/',
                    controls=[
                        ft.Container(
                            content=top_page_content,
                            expand=True,
                            alignment=ft.Alignment.CENTER
                        )
                    ]
                )
            )

        page.update()

    page.on_route_change=route_change
    await route_change(None)

ft.run(main)    
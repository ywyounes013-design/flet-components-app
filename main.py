import flet as ft
import sqlite3
from Components.Text import Txt
from Components.Button import Button
from Components.Input import Input
from email.message import EmailMessage
import smtplib
import os
import json

USERS_FOLDER = "Users"

os.makedirs(USERS_FOLDER, exist_ok=True)

conn = None
cursor = None

if not os.path.exists(USERS_FOLDER) and os.path.getsize(USERS_FOLDER) > 0:
    DB_FILE = ""
    USER_FILE = ""

else:
    None    

IDs=[]

async def main(page:ft.Page):
    global output
    global IDs
    global conn, cursor
    global DB_FILE, USER_FILE

    page.theme_mode=ft.ThemeMode.SYSTEM

    def setup_user(username_value):
        global conn, cursor
        global DB_FILE, USER_FILE

        safe_username = username_value.strip().replace(" ", "_")

        user_folder = os.path.join(
            USERS_FOLDER,
            safe_username
        )

        os.makedirs(user_folder, exist_ok=True)

        DB_FILE = os.path.join(
            user_folder,
            "Password_and_email_info.db"
        )

        USER_FILE = os.path.join(
            user_folder,
            "user_info.json"
        )

        conn = sqlite3.connect(DB_FILE)

        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Pass_Email_Info (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                App_name TEXT,
                Email TEXT,
                Password TEXT
            )
        """)

        conn.commit()

        return safe_username

    app_name=Input(label="The App's name", w=140, bor_col='orange', bg='black', expand=True)
    email=Input(label="Login ID/Email", w=440, bor_col='orange', bg='black', h=50, expand=True)
    Pass=Input(label="Password", w=140, bor_col='orange', bg='black', expand=True)

    database_table=ft.DataTable(
        columns=[
            ft.DataColumn(Txt("App")), 
            ft.DataColumn(Txt('...', size=20)),
            ft.DataColumn(Txt(''))
        ],

        rows=[],
        width=120, 
        height=120,
        heading_row_color='red',
        data_row_color='blue'
    )

    def Details(row_id):
        cursor.execute(
            "SELECT App_name, Email, Password FROM Pass_Email_Info WHERE id=?",
            (row_id,)
        )

        result = cursor.fetchone()

        if result:
            name, mail, password = result

            more_details = ft.AlertDialog(
                content=ft.Container(
                    ft.Column([
                        Txt(f"App Name: {name}"),
                        Txt(f"Email: {mail}"),
                        Txt(f"Password: {password}")
                    ]),
                    width=200,
                    height=200,
                ),
            )

            page.overlay.append(more_details)
            more_details.open = True
            page.update()

    def Show_Table(e):
        database_table.rows.clear()

        cursor.execute("SELECT id, App_name FROM Pass_Email_Info")
        rows=cursor.fetchall()

        for row in rows:
            row_id = row[0]
            app_name_db = row[1]

            database_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(Txt(app_name_db, size=16)),
                        ft.DataCell(
                            Button(
                                "View",
                                click=lambda e, id=row_id: Details(id),
                                bg='transparent', 
                                color='white',
                                w=80
                            ),
                        ),
                        ft.DataCell(
                            Button(
                                icon=ft.Icons.DELETE,
                                click=lambda e, id=row_id: Delete(id),
                                w=55,
                                bg='transparent',
                                color='white'
                            )
                        )
                    ]
                )
            )

        page.update()

    def Delete(row_id):
        cursor.execute(
            "DELETE FROM Pass_Email_Info WHERE id=?",
            (row_id, )
        )

        conn.commit()

        Show_Table(e=None)

    def Add_to_Database(e):
        global IDs

        IDs.clear()

        if app_name.value and Pass.value and email.value:

            cursor.execute(
                """
                INSERT INTO Pass_Email_Info
                (App_name, Email, Password)
                VALUES (?, ?, ?)
                """,
                (
                    app_name.value,
                    email.value,
                    Pass.value
                )
            )

            conn.commit()

            app_name.value=''
            Pass.value=''
            email.value=''

            page.update()

    async def Go_Security():
        page.route='/security'
        await route_change(None)

    async def Go_Home():
        page.route='/'
        await route_change(None)

    output=Txt(size=40)

    async def Send_Whatsapp():
        with open(USER_FILE, 'r') as user:
            user_data=json.load(user)

        if user_data['phone']:
            phone=user_data['phone'].removeprefix('+').removeprefix(' ').removeprefix('-')

            await page.launch_url(
                f"whatsapp://send?phone={phone}&text=Your PIN is {user_data['PIN']}"
            )

    async def Send_Email():
        try:
            with open(USER_FILE, "r") as user:
                user_data = json.load(user)

            if user_data["email"]:
                msg = EmailMessage()

                msg["Subject"] = "Your PIN"
                msg["From"] = "y.w.younes013@gmail.com"
                msg["To"] = user_data["email"]

                msg.set_content(
                    f"Your PIN is {user_data['PIN']}"
                )

                with smtplib.SMTP_SSL(
                    "smtp.gmail.com",
                    465
                ) as smtp:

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
        title=Txt(
            "Select One",
            size=45,
            text_pos=ft.TextAlign.CENTER
        ),

        content=ft.Container(
            content=ft.Column(
                [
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

        with open(USER_FILE, 'r') as user:
            user_data=json.load(user)

        if PIN.value == user_data['PIN']:
            output.value="The PIN is correct."
            output.color='green'

            await Go_Home()

        else:
            output.value="The PIN is wrong."
            output.color='red'

            page.update()

    PIN=Input(
        label="PIN",
        bor_col='orange',
        bg='black',
        color='white',
        expand=True,
        h=100
    )

    submit_pin=Button(
        'Submit',
        bg='blue',
        click=Allow
    )

    security_page = ft.Container(
        content=ft.Column(
            [
                Txt(
                    "Security Check",
                    size=40,
                    color="black",
                    margin=ft.Margin.only(top=30)
                ),

                ft.Column(
                    [
                        PIN, 
                        submit_pin
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER
                ),

                output,

                ft.Container(
                    Button(
                        'Forgot PIN?',
                        click=open_popup,
                        w=200,
                        margin=ft.Margin.only(top=200)
                    ),
                    alignment=ft.Alignment.BOTTOM_CENTER
                )
            ],

            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=35,
            expand=True,
        ),

        bgcolor="white",
        expand=True,
        alignment=ft.Alignment.CENTER,
        border_radius=45,
    )

    username=Input(
        label="Username",
        bor_col='orange',
        expand=True,
        bor_rad=45,
        color='white'
    )

    email_register=Input(
        label="Email",
        bor_col='orange',
        expand=True,
        bor_rad=45,
        color='white'
    )

    phonenumber=Input(
        label="Phone Number",
        bor_col='orange',
        expand=True,
        bor_rad=45,
        color='white'
    )

    reg_pin=Input(
        label='Enter a new PIN',
        bor_col='orange',
        expand=True,
        bor_rad=45,
        color='white'
    )

    async def create_new_pin(e):
        global output

        if reg_pin.value and username.value:

            setup_user(username.value)

            user_data={
                'username':username.value,
                'email':email_register.value,
                'phone':phonenumber.value,
                'PIN':reg_pin.value
            }

            with open(USER_FILE, 'w') as pin:
                json.dump(user_data, pin)

            await Go_Security()

        else:
            output.value='You forgot to enter your username or PIN.'

    register_page=ft.Container(
        content=ft.Column(
            [
                Txt(
                    "Registeration",
                    size=45,
                    color='black',
                    margin=ft.Margin.only(top=40)
                ),

                username,
                email_register,
                phonenumber,
                reg_pin,

                Button(
                    'Save',
                    icon=ft.Icons.SAVE,
                    click=create_new_pin,
                    margin=ft.Margin.only(top=50, bottom=20),
                    w=200,
                    bg='blue',
                    color='white'
                ),

                Txt(
                   "Just press 'Save' if you already made a username before" ,
                   color='black'
                )
            ],

            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=25
        ),

        alignment=ft.Alignment.CENTER,
        bgcolor='white',
        border_radius=45,
    )

    top_page_content=ft.Container(
        content=ft.Column(
            [
                Txt(
                    "Password Saver App",
                    size=20,
                    color='black',
                    margin=ft.Margin.only(top=30)
                ),

                ft.Row(
                    controls=[
                        ft.Container(app_name, expand=True),
                        ft.Container(Pass, expand=True),
                    ],
                    spacing=10
                ),

                email,

                ft.Row(
                    [
                        Button(
                            "Save",
                            icon=ft.Icons.SAVE,
                            click=Add_to_Database
                        ),

                        Button(
                            "Display Table",
                            click=Show_Table
                        )
                    ],

                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),

                ft.Container(
                    content=database_table,
                    width=page.width
                )
            ],

            scroll=ft.Scrollbar(
                interactive=True,
                thumb_visibility=True,
                orientation=ft.ScrollbarOrientation.BOTTOM
            ),

            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.START,
            spacing=25
        ),

        alignment=ft.Alignment.TOP_CENTER,
        bgcolor='white',
        width=min(page.width * 0.9, 500),
        border_radius=45,
        expand=True
    )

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

    if os.path.exists(USERS_FOLDER) and len(os.listdir(USERS_FOLDER)) > 0:

        first_user = os.listdir(USERS_FOLDER)[0]

        setup_user(first_user)

        page.route = "/security"

    else:
        page.route = "/register"

    await route_change(None)

ft.run(main)
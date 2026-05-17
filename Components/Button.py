import flet as ft

def Button(content='', 
        color='', 
        bg='', 
        w=110, 
        h=40, 
        click=None, 
        icon:ft.IconData=None, 
        visible:bool=True, 
        icon_color='',
        margin=ft.Margin.only(left=0, right=0, top=0, bottom=0)):
    return ft.Button(
        content=content,
        width=w,
        height=h,
        color=color,
        on_click=click,
        visible=visible,
        icon_color=icon_color,
        bgcolor=bg,
        icon=icon,
        margin=margin
    )
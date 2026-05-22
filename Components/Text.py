import flet as ft
    
def Txt(text="", text_pos=ft.TextAlign.START, font='Arial', size=14, font_type=ft.FontWeight.NORMAL, bg=None, color=None, margin=ft.Margin.only(left=0, right=0, top=0, bottom=0), maxlines:int=None):
    '''
    The Txt() function is almost the same as ft.Text() in flet, but shorter.
    '''
    return ft.Text(
        value=text,
        text_align=text_pos,
        font_family=font,
        size=size,
        weight=font_type,
        bgcolor=bg,
        color=color,
        margin=margin,
        max_lines=maxlines
    )
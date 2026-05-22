import flet as ft

def Input(
        text='',
        label='',
        hint='', 
        rtl:bool=False,
        visible:bool=True, 
        bg='', 
        color='', 
        w=None,
        bor_col='',
        bor_rad=0,
        h=50,
        expand:bool=False,
        key_type:ft.KeyboardType=None):
    return ft.TextField(
        value=text,
        label=label,
        hint_text=hint,
        rtl=rtl,
        bgcolor=bg,
        color=color,
        expand=expand,
        border_color=bor_col,
        border_radius=bor_rad,
        visible=visible,
        width=w,
        height=h,
        keyboard_type=key_type
    )
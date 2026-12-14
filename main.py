
import flet as ft

from datetime import date
from database import create_tables
from users import register_user, login_user
from product_scraper import extract_product

from wishlist import (
    get_products,
    add_product,
    update_product,
    delete_product,
    get_share_token,
    get_user_by_share_token,
    get_products_for_viewer,
    set_product_status,
    remove_product_status,
    get_wishlists,
    add_wishlist,
    update_wishlist,
    delete_wishlist,
    move_product
)


def main(page: ft.Page):
    # --------------------------------------------------
    # CONFIGURARE
    # --------------------------------------------------

    page.title = "InstaGenie"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed="#C13584")
    page.scroll = ft.ScrollMode.AUTO

    create_tables()

    current_user = None
    current_wishlist_id = None
    dark_mode = False

    PINK = "#C13584"
    PURPLE = "#833AB4"
    ORANGE = "#F77737"

    def colors():
        if dark_mode:
            return {
                "background": "#121212",
                "surface": "#1E1E1E",
                "text": "#FFFFFF",
                "secondary": "#AAAAAA",
                "border": "#383838",
                "input": "#292929"
            }

        return {
            "background": "#FFFFFF",
            "surface": "#FFFFFF",
            "text": "#202020",
            "secondary": "#777777",
            "border": "#E5E5E5",
            "input": "#F7F7F7"
        }

    def apply_theme():
        c = colors()
        page.bgcolor = c["background"]
        page.theme_mode = (
            ft.ThemeMode.DARK if dark_mode
            else ft.ThemeMode.LIGHT
        )

    def show_message(message):
        print(message)

        snack_bar = ft.SnackBar(
            content=ft.Text(message)
        )

        page.snack_bar = snack_bar
        snack_bar.open = True
        page.update()

    def title_text(value, size=22):
        return ft.Text(
            value,
            size=size,
            weight=ft.FontWeight.BOLD,
            color=colors()["text"]
        )

    def secondary_text(value, size=13):
        return ft.Text(
            value,
            size=size,
            color=colors()["secondary"]
        )

    def primary_button(label, on_click, icon=None, expand=False):
        return ft.Button(
            label,
            icon=icon,
            expand=expand,
            on_click=on_click,
            style=ft.ButtonStyle(
                bgcolor=PINK,
                color=ft.Colors.WHITE,
                shape=ft.RoundedRectangleBorder(radius=10)
            )
        )

    def back_button(on_click):
        return ft.IconButton(
            icon=ft.Icons.ARROW_BACK,
            icon_color=colors()["text"],
            on_click=on_click
        )

    def screen_header(title, back_action=None, right_action=None):
        controls = []

        if back_action:
            controls.append(back_button(back_action))

        controls.append(
            ft.Text(
                title,
                size=21,
                weight=ft.FontWeight.BOLD,
                color=colors()["text"],
                expand=True
            )
        )

        if right_action:
            controls.append(right_action)

        return ft.Container(
            padding=ft.Padding.symmetric(horizontal=12, vertical=8),
            content=ft.Row(
                controls,
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            )
        )

    def page_container(content, padding=16):
        return ft.Container(
            expand=True,
            bgcolor=colors()["background"],
            padding=padding,
            content=content
        )

    def toggle_theme(e=None):
        nonlocal dark_mode
        dark_mode = not dark_mode
        apply_theme()

        if current_user:
            show_home(current_user)
        else:
            show_login()

    # --------------------------------------------------
    # NAVIGARE
    # --------------------------------------------------

    def bottom_navigation(user, selected="profile"):
        c = colors()

        def nav_item(icon, label, key, action):
            active = selected == key

            return ft.Container(
                expand=True,
                padding=8,
                content=ft.Column(
                    [
                        ft.Icon(
                            icon,
                            size=23,
                            color=PINK if active else c["secondary"]
                        ),
                        ft.Text(
                            label,
                            size=10,
                            color=PINK if active else c["secondary"],
                            weight=(
                                ft.FontWeight.BOLD
                                if active else ft.FontWeight.NORMAL
                            )
                        )
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=3
                ),
                on_click=action
            )

        return ft.Container(
            bgcolor=c["surface"],
            border=ft.Border(
                top=ft.BorderSide(1, c["border"])
            ),
            padding=ft.Padding.symmetric(vertical=5, horizontal=8),
            content=ft.Row(
                [
                    nav_item(
                        ft.Icons.PERSON_OUTLINE,
                        "Profil",
                        "profile",
                        lambda e: show_home(user)
                    ),
                    nav_item(
                        ft.Icons.FAVORITE_BORDER,
                        "Colecții",
                        "collections",
                        lambda e: show_home(user)
                    ),
                    nav_item(
                        ft.Icons.SHARE_OUTLINED,
                        "Distribuie",
                        "share",
                        lambda e: show_share_code(user)
                    ),
                    nav_item(
                        ft.Icons.GROUP_OUTLINED,
                        "Prieteni",
                        "friends",
                        show_enter_share_code
                    )
                ],
                alignment=ft.MainAxisAlignment.SPACE_AROUND
            )
        )

    # --------------------------------------------------
    # PAGINA PRINCIPALĂ / PROFIL
    # --------------------------------------------------

    def show_home(user):
        nonlocal current_user
        current_user = user

        apply_theme()
        page.clean()

        c = colors()
        wishlists = get_wishlists(user["id"])

        total_products = sum(
            len(get_products(user["id"], wishlist[0]))
            for wishlist in wishlists
        )

        initial = (
            user["name"][:1].upper()
            if user["name"] else "I"
        )

        header = ft.Container(
            padding=ft.Padding.symmetric(horizontal=16, vertical=12),
            content=ft.Row(
                [
                    ft.Row(
                        [
                            ft.Icon(
                                ft.Icons.AUTO_AWESOME,
                                color=PINK,
                                size=25
                            ),
                            ft.Text(
                                "InstaGenie",
                                size=25,
                                weight=ft.FontWeight.BOLD,
                                color=c["text"]
                            )
                        ],
                        spacing=7
                    ),
                    ft.Row(
                        [
                            ft.IconButton(
                                icon=(
                                    ft.Icons.DARK_MODE_OUTLINED
                                    if not dark_mode
                                    else ft.Icons.LIGHT_MODE_OUTLINED
                                ),
                                tooltip="Schimbă tema",
                                on_click=toggle_theme
                            ),
                            ft.IconButton(
                                icon=ft.Icons.ADD_BOX_OUTLINED,
                                icon_size=26,
                                tooltip="Creează colecție",
                                on_click=lambda e: show_wishlist_form(user)
                            )
                        ]
                    )
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            )
        )

        avatar = ft.Container(
            width=88,
            height=88,
            border_radius=50,
            padding=3,
            border=ft.Border.all(3, PINK),
            alignment=ft.Alignment.CENTER,
            content=ft.CircleAvatar(
                radius=39,
                bgcolor=PURPLE,
                content=ft.Text(
                    initial,
                    size=32,
                    color=ft.Colors.WHITE,
                    weight=ft.FontWeight.BOLD
                )
            )
        )

        def statistic(number, label):
            return ft.Column(
                [
                    ft.Text(
                        str(number),
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=c["text"]
                    ),
                    ft.Text(
                        label,
                        size=12,
                        color=c["secondary"]
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=3
            )

        profile_stats = ft.Row(
            [
                avatar,
                ft.Container(expand=True),
                statistic(len(wishlists), "Colecții"),
                ft.Container(width=12),
                statistic(total_products, "Produse"),
                ft.Container(width=8)
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )

        profile_description = ft.Column(
            [
                ft.Text(
                    user["name"],
                    weight=ft.FontWeight.BOLD,
                    size=15,
                    color=c["text"]
                ),
                ft.Text(
                    f"@{user['username']}",
                    size=13,
                    color=c["secondary"]
                ),
                ft.Text(
                    "Colecționez lucrurile pe care mi le doresc.",
                    size=13,
                    color=c["text"]
                )
            ],
            spacing=3
        )

        profile_buttons = ft.Row(
            [
                ft.Button(
                    "Editează profilul",
                    expand=True,
                    on_click=lambda e: show_message(
                        "Editarea profilului va fi disponibilă ulterior."
                    )
                ),
                ft.Button(
                    "Distribuie",
                    expand=True,
                    icon=ft.Icons.SHARE,
                    on_click=lambda e: show_share_code(user)
                )
            ],
            spacing=8
        )

        collections_header = ft.Row(
            [
                title_text("Colecțiile mele", 18),
                ft.Container(expand=True),
                ft.TextButton(
                    "Vezi toate",
                    on_click=lambda e: show_all_collections(user)
                )
            ]
        )

        collection_controls = []

        for wishlist in wishlists:
            wishlist_id = wishlist[0]
            wishlist_name = wishlist[1]

            collection_controls.append(
                ft.Container(
                    width=82,
                    on_click=lambda e, wid=wishlist_id:
                    show_wishlist(user, wid),
                    content=ft.Column(
                        [
                            ft.Container(
                                width=68,
                                height=68,
                                border_radius=50,
                                padding=3,
                                border=ft.Border.all(2, PINK),
                                alignment=ft.Alignment.CENTER,
                                content=ft.Container(
                                    width=58,
                                    height=58,
                                    border_radius=50,
                                    bgcolor=c["surface"],
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Icon(
                                        ft.Icons.FAVORITE,
                                        color=PINK,
                                        size=27
                                    )
                                )
                            ),
                            ft.Text(
                                wishlist_name,
                                size=11,
                                color=c["text"],
                                max_lines=2,
                                text_align=ft.TextAlign.CENTER,
                                overflow=ft.TextOverflow.ELLIPSIS
                            )
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=5
                    )
                )
            )

        collection_controls.append(
            ft.Container(
                width=82,
                on_click=lambda e: show_wishlist_form(user),
                content=ft.Column(
                    [
                        ft.Container(
                            width=68,
                            height=68,
                            border_radius=50,
                            border=ft.Border.all(2, c["border"]),
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                ft.Icons.ADD,
                                color=c["text"],
                                size=30
                            )
                        ),
                        ft.Text(
                            "Nouă",
                            size=11,
                            color=c["text"]
                        )
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=5
                )
            )
        )

        collections = ft.Row(
            collection_controls,
            spacing=12,
            scroll=ft.ScrollMode.AUTO
        )

        profile_content = ft.Column(
            [
                header,
                ft.Divider(color=c["border"], height=1),
                profile_stats,
                profile_description,
                profile_buttons,
                ft.Divider(color=c["border"]),
                collections_header,
                collections,
                ft.Divider(color=c["border"]),
                ft.Container(
                    padding=12,
                    border_radius=12,
                    bgcolor=c["surface"],
                    border=ft.Border.all(1, c["border"]),
                    content=ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Icon(
                                        ft.Icons.GROUP_OUTLINED,
                                        color=PINK
                                    ),
                                    title_text("Wishlist-uri de la prieteni", 15)
                                ]
                            ),
                            secondary_text(
                                "Descoperă produsele dorite de prietenii tăi."
                            ),
                            primary_button(
                                "Accesează un wishlist",
                                show_enter_share_code,
                                ft.Icons.ARROW_FORWARD,
                                True
                            )
                        ],
                        spacing=10
                    )
                ),
                ft.TextButton(
                    "Deconectare",
                    icon=ft.Icons.LOGOUT,
                    on_click=show_login
                )
            ],
            spacing=14,
            expand=True
        )

        page.add(
            ft.Column(
                [
                    page_container(profile_content, 0),
                    bottom_navigation(user, "profile")
                ],
                spacing=0,
                expand=True
            )
        )

        page.update()

    # --------------------------------------------------
    # TOATE COLECTIILE
    # --------------------------------------------------

    def show_all_collections(user):
        apply_theme()
        page.clean()

        c = colors()
        wishlists = get_wishlists(user["id"])

        controls = [
            screen_header(
                "Colecțiile mele",
                lambda e: show_home(user),
                ft.IconButton(
                    icon=ft.Icons.ADD,
                    on_click=lambda e: show_wishlist_form(user)
                )
            )
        ]

        if not wishlists:
            controls.append(
                secondary_text("Nu ai creat încă nicio colecție.")
            )

        for wishlist in wishlists:
            wid = wishlist[0]
            name = wishlist[1]
            count = len(get_products(user["id"], wid))

            controls.append(
                ft.Container(
                    padding=12,
                    border_radius=12,
                    border=ft.Border.all(1, c["border"]),
                    bgcolor=c["surface"],
                    content=ft.Row(
                        [
                            ft.Container(
                                width=48,
                                height=48,
                                border_radius=12,
                                bgcolor="#FCE4F1",
                                alignment=ft.Alignment.CENTER,
                                content=ft.Icon(
                                    ft.Icons.FAVORITE,
                                    color=PINK
                                )
                            ),
                            ft.Column(
                                [
                                    ft.Text(
                                        name,
                                        weight=ft.FontWeight.BOLD,
                                        color=c["text"]
                                    ),
                                    secondary_text(f"{count} produse")
                                ],
                                spacing=3,
                                expand=True
                            ),
                            ft.IconButton(
                                icon=ft.Icons.EDIT_OUTLINED,
                                tooltip="Redenumește",
                                on_click=lambda e, w=wishlist:
                                show_wishlist_form(user, w)
                            ),
                            ft.IconButton(
                                icon=ft.Icons.DELETE_OUTLINE,
                                icon_color=ft.Colors.RED,
                                tooltip="Șterge",
                                on_click=lambda e, w=wid:
                                remove_wishlist(w, user)
                            ),
                            ft.IconButton(
                                icon=ft.Icons.CHEVRON_RIGHT,
                                on_click=lambda e, w=wid:
                                show_wishlist(user, w)
                            )
                        ]
                    )
                )
            )

        page.add(
            page_container(
                ft.Column(controls, spacing=12),
                14
            )
        )

        page.update()

    # --------------------------------------------------
    # CREARE / REDENUMIRE COLECTIE
    # --------------------------------------------------

    def show_wishlist_form(user, wishlist=None):
        apply_theme()
        page.clean()

        c = colors()
        editing = wishlist is not None

        name = ft.TextField(
            label="Numele colecției",
            value=wishlist[1] if editing else "",
            border_radius=10,
            filled=True,
            bgcolor=c["input"]
        )

        def submit(e):
            wishlist_name = (name.value or "").strip()

            if not wishlist_name:
                show_message("Introdu un nume pentru colecție.")
                return

            try:
                if editing:
                    update_wishlist(
                        wishlist[0],
                        user["id"],
                        wishlist_name
                    )
                    show_message("Colecție redenumită!")
                else:
                    add_wishlist(user["id"], wishlist_name)
                    show_message("Colecție creată!")

                show_home(user)

            except Exception as ex:
                print("Eroare colecție:", repr(ex))
                show_message(str(ex))

        page.add(
            page_container(
                ft.Column(
                    [
                        screen_header(
                            "Colecție",
                            lambda e: show_home(user)
                        ),
                        ft.Container(height=20),
                        ft.Icon(
                            ft.Icons.FAVORITE,
                            size=55,
                            color=PINK
                        ),
                        title_text(
                            "Redenumește colecția"
                            if editing else "Creează o colecție nouă"
                        ),
                        secondary_text(
                            "Organizează produsele pe care ți le dorești."
                        ),
                        name,
                        primary_button(
                            "Salvează",
                            submit,
                            ft.Icons.CHECK,
                            True
                        )
                    ],
                    spacing=15,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER
                )
            )
        )

        page.update()

    def remove_wishlist(wishlist_id, user):
        try:
            delete_wishlist(wishlist_id, user["id"])
            show_message("Colecție ștearsă.")
            show_all_collections(user)

        except Exception as ex:
            print("Eroare ștergere colecție:", repr(ex))
            show_message(str(ex))

    # --------------------------------------------------
    # AUTENTIFICARE
    # --------------------------------------------------

    def show_register(e=None):
        apply_theme()
        page.clean()

        c = colors()

        name = ft.TextField(label="Nume complet", filled=True)
        username = ft.TextField(label="Username", filled=True)
        birth_date = ft.TextField(
            label="Data nașterii (YYYY-MM-DD)",
            filled=True
        )
        password = ft.TextField(
            label="Parolă",
            password=True,
            can_reveal_password=True,
            filled=True
        )

        def submit(e):
            nume = (name.value or "").strip()
            user_name = (username.value or "").strip()
            data_nasterii = (birth_date.value or "").strip()
            parola = password.value or ""

            if not nume or not user_name or not data_nasterii or not parola:
                show_message("Completează toate câmpurile.")
                return

            try:
                date.fromisoformat(data_nasterii)
            except ValueError:
                show_message("Data trebuie să fie în format YYYY-MM-DD.")
                return

            if len(parola) < 8:
                show_message("Parola trebuie să aibă minimum 8 caractere.")
                return

            try:
                success, message = register_user(
                    user_name,
                    nume,
                    data_nasterii,
                    parola
                )

                show_message(message)

                if success:
                    show_login()

            except Exception as ex:
                print("Eroare înregistrare:", repr(ex))
                show_message("A apărut o eroare la salvarea contului.")

        page.add(
            page_container(
                ft.Column(
                    [
                        ft.Container(height=35),
                        ft.Icon(
                            ft.Icons.AUTO_AWESOME,
                            color=PINK,
                            size=55
                        ),
                        title_text("InstaGenie", 30),
                        secondary_text("Creează-ți propriul wishlist."),
                        ft.Container(height=15),
                        name,
                        username,
                        birth_date,
                        password,
                        primary_button(
                            "Creează cont",
                            submit,
                            ft.Icons.PERSON_ADD,
                            True
                        ),
                        ft.TextButton(
                            "Ai deja cont? Autentifică-te",
                            on_click=show_login
                        ),
                        ft.TextButton(
                            "Schimbă tema",
                            on_click=toggle_theme
                        )
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=13
                )
            )
        )

        page.update()

    def show_login(e=None):
        nonlocal current_user, current_wishlist_id

        current_user = None
        current_wishlist_id = None

        apply_theme()
        page.clean()

        c = colors()

        username = ft.TextField(
            label="Username",
            filled=True,
            border_radius=10
        )

        password = ft.TextField(
            label="Parolă",
            password=True,
            can_reveal_password=True,
            filled=True,
            border_radius=10
        )

        def submit(e):
            user_name = (username.value or "").strip()
            parola = password.value or ""

            if not user_name or not parola:
                show_message("Completează username-ul și parola.")
                return

            try:
                user = login_user(user_name, parola)

                if user:
                    show_home(user)
                else:
                    show_message("Username sau parolă incorectă.")

            except Exception as ex:
                print("Eroare autentificare:", repr(ex))
                show_message("A apărut o eroare la autentificare.")

        page.add(
            page_container(
                ft.Column(
                    [
                        ft.Container(height=45),
                        ft.Container(
                            width=95,
                            height=95,
                            border_radius=30,
                            bgcolor="#FCE4F1",
                            alignment=ft.Alignment.CENTER,
                            content=ft.Icon(
                                ft.Icons.AUTO_AWESOME,
                                color=PINK,
                                size=52
                            )
                        ),
                        title_text("InstaGenie", 32),
                        secondary_text("Toate dorințele tale, într-un singur loc."),
                        ft.Container(height=20),
                        username,
                        password,
                        primary_button(
                            "Intră în cont",
                            submit,
                            ft.Icons.LOGIN,
                            True
                        ),
                        ft.TextButton(
                            "Nu ai cont? Înregistrează-te",
                            on_click=show_register
                        ),
                        ft.TextButton(
                            "Schimbă tema",
                            on_click=toggle_theme
                        )
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=14
                )
            )
        )

        page.update()

    # --------------------------------------------------
    # WISHLIST PROPRIU
    # --------------------------------------------------

    def show_wishlist(user, wishlist_id=None):
        nonlocal current_wishlist_id

        apply_theme()
        page.clean()

        c = colors()
        wishlists = get_wishlists(user["id"])

        if not wishlists:
            show_message("Nu ai nicio colecție.")
            show_home(user)
            return

        if wishlist_id is None:
            wishlist_id = wishlists[0][0]

        selected_wishlist = next(
            (w for w in wishlists if w[0] == wishlist_id),
            None
        )

        if selected_wishlist is None:
            show_message("Colecția nu a fost găsită.")
            show_home(user)
            return

        current_wishlist_id = wishlist_id

        products = get_products(user["id"], wishlist_id)

        header = screen_header(
            selected_wishlist[1],
            lambda e: show_home(user),
            ft.IconButton(
                icon=ft.Icons.ADD,
                icon_size=25,
                tooltip="Adaugă produs",
                on_click=lambda e: show_product_form(
                    user, None, wishlist_id
                )
            )
        )

        collection_actions = ft.Row(
            [
                ft.OutlinedButton(
                    "Distribuie",
                    icon=ft.Icons.SHARE,
                    on_click=lambda e: show_share_code(user, wishlist_id)
                ),
                ft.OutlinedButton(
                    "Redenumește",
                    icon=ft.Icons.EDIT,
                    on_click=lambda e: show_wishlist_form(
                        user, selected_wishlist
                    )
                ),
                ft.OutlinedButton(
                    "Șterge",
                    icon=ft.Icons.DELETE_OUTLINE,
                    on_click=lambda e: remove_wishlist(
                        wishlist_id, user
                    )
                )
            ],
            wrap=True
        )

        product_cards = []

        for product in products:
            (
                product_id,
                product_name,
                image_url,
                product_url,
                price,
                description
            ) = product

            if image_url:
                image_content = ft.Image(
                    src=image_url,
                    width=180,
                    height=155,
                    fit=ft.BoxFit.COVER
                )
            else:
                image_content = ft.Container(
                    width=180,
                    height=155,
                    bgcolor=c["input"],
                    alignment=ft.Alignment.CENTER,
                    content=ft.Icon(
                        ft.Icons.IMAGE_OUTLINED,
                        size=45,
                        color=c["secondary"]
                    )
                )

            image_container = ft.Container(
                height=155,
                alignment=ft.Alignment.CENTER,
                border_radius=10,
                clip_behavior=ft.ClipBehavior.HARD_EDGE,
                content=image_content
            )

            details = [
                ft.Text(
                    product_name,
                    size=13,
                    weight=ft.FontWeight.BOLD,
                    color=c["text"],
                    max_lines=2,
                    overflow=ft.TextOverflow.ELLIPSIS
                )
            ]

            if price:
                details.append(
                    ft.Text(
                        price,
                        size=15,
                        weight=ft.FontWeight.BOLD,
                        color=PINK
                    )
                )

            if description:
                details.append(
                    ft.Text(
                        description,
                        size=11,
                        color=c["secondary"],
                        max_lines=3,
                        overflow=ft.TextOverflow.ELLIPSIS
                    )
                )

            actions = [
                ft.IconButton(
                    icon=ft.Icons.EDIT_OUTLINED,
                    tooltip="Editează",
                    on_click=lambda e, p=product, wid=wishlist_id:
                    show_product_form(user, p, wid)
                ),
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE,
                    tooltip="Șterge",
                    icon_color=ft.Colors.RED,
                    on_click=lambda e, pid=product_id, wid=wishlist_id:
                    remove_product(pid, user, wid)
                )
            ]

            details.append(
                ft.Row(
                    actions,
                    alignment=ft.MainAxisAlignment.END,
                    spacing=0
                )
            )

            if product_url and product_url.strip():
                details.append(
                    ft.Button(
                        "Deschide magazinul",
                        icon=ft.Icons.OPEN_IN_NEW,
                        action=ft.OpenUrl(
                            product_url,
                            target=ft.UrlTarget.BLANK
                        ),
                        expand=True
                    )
                )

            product_cards.append(
                ft.Container(
                    expand=True,
                    padding=8,
                    border_radius=12,
                    bgcolor=c["surface"],
                    border=ft.Border.all(1, c["border"]),
                    content=ft.Column(
                        [
                            image_container,
                            ft.Column(details, spacing=5)
                        ],
                        spacing=8
                    )
                )
            )

        product_rows = []

        for i in range(0, len(product_cards), 2):
            row_controls = [product_cards[i]]

            if i + 1 < len(product_cards):
                row_controls.append(product_cards[i + 1])
            else:
                row_controls.append(ft.Container(expand=True))

            product_rows.append(
                ft.Row(
                    row_controls,
                    spacing=9,
                    vertical_alignment=ft.CrossAxisAlignment.START
                )
            )

        if not products:
            product_rows.append(
                ft.Container(
                    padding=35,
                    alignment=ft.Alignment.CENTER,
                    content=ft.Column(
                        [
                            ft.Icon(
                                ft.Icons.SHOPPING_BAG_OUTLINED,
                                size=60,
                                color=c["secondary"]
                            ),
                            title_text("Colecția este goală", 17),
                            secondary_text(
                                "Adaugă primul produs pe care ți-l dorești."
                            ),
                            primary_button(
                                "Adaugă produs",
                                lambda e: show_product_form(
                                    user, None, wishlist_id
                                ),
                                ft.Icons.ADD
                            )
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12
                    )
                )
            )

        content = ft.Column(
            [
                header,
                ft.Container(
                    padding=ft.Padding.symmetric(horizontal=14),
                    content=ft.Column(
                        [
                            secondary_text(f"{len(products)} produse"),
                            collection_actions,
                            ft.Divider(color=c["border"]),
                            ft.Column(
                                product_rows,
                                spacing=10
                            )
                        ],
                        spacing=12
                    )
                )
            ],
            spacing=5,
            expand=True,
            scroll=ft.ScrollMode.AUTO
        )

        page.add(
            ft.Column(
                [
                    content,
                    bottom_navigation(user, "collections")
                ],
                spacing=0,
                expand=True
            )
        )

        page.update()

    # --------------------------------------------------
    # ADAUGARE / MODIFICARE PRODUS
    # --------------------------------------------------

    def show_product_form(user, product=None, wishlist_id=None):
        apply_theme()
        page.clean()

        c = colors()

        if wishlist_id is None:
            wishlist_id = current_wishlist_id

        editing = product is not None

        name = ft.TextField(
            label="Numele produsului",
            value=product[1] if editing else "",
            filled=True
        )

        image_url = ft.TextField(
            label="Link imagine",
            value=product[2] if editing else "",
            filled=True
        )

        product_url = ft.TextField(
            label="Link magazin",
            value=product[3] if editing else "",
            filled=True
        )

        price = ft.TextField(
            label="Preț produs",
            value=product[4] if editing else "",
            filled=True
        )

        description = ft.TextField(
            label="Descriere produs",
            value=product[5] if editing else "",
            multiline=True,
            min_lines=3,
            max_lines=5,
            filled=True
        )

        extracted_info = ft.Text(
            "",
            size=12,
            color=c["secondary"]
        )

        def extract_information(e):
            url = (product_url.value or "").strip()

            if not url:
                show_message("Introdu mai întâi linkul produsului.")
                return

            extracted_info.value = "Se extrag informațiile..."
            page.update()

            try:
                data = extract_product(url)

                if data.get("name"):
                    name.value = data["name"]

                if data.get("image"):
                    image_url.value = data["image"]

                if data.get("price"):
                    price.value = data["price"]

                if data.get("description"):
                    description.value = data["description"]

                extracted_info.value = (
                    "Informații extrase. Verifică datele înainte de salvare."
                )

                show_message("Extragerea s-a încheiat.")

            except Exception as ex:
                print("Eroare extragere:", repr(ex))
                extracted_info.value = (
                    "Extragerea nu a reușit. Completează manual."
                )
                show_message("Nu am putut extrage informațiile.")

            page.update()

        def submit(e):
            product_name = (name.value or "").strip()
            image = (image_url.value or "").strip()
            url = (product_url.value or "").strip()
            product_price = (price.value or "").strip()
            product_description = (description.value or "").strip()

            if not product_name:
                show_message("Numele produsului este obligatoriu.")
                return

            try:
                if editing:
                    update_product(
                        product[0],
                        user["id"],
                        product_name,
                        image,
                        url,
                        product_price,
                        product_description
                    )
                    show_message("Produs modificat!")
                else:
                    add_product(
                        user["id"],
                        product_name,
                        image,
                        url,
                        wishlist_id,
                        price=product_price,
                        description=product_description
                    )
                    show_message("Produs adăugat!")

                show_wishlist(user, wishlist_id)

            except Exception as ex:
                print("Eroare produs:", repr(ex))
                show_message("Nu am putut salva produsul.")

        page.add(
            page_container(
                ft.Column(
                    [
                        screen_header(
                            "Produs",
                            lambda e: show_wishlist(user, wishlist_id)
                        ),
                        title_text(
                            "Modifică produsul"
                            if editing else "Adaugă un produs nou"
                        ),
                        secondary_text(
                            "Introdu linkul produsului pentru a încerca "
                            "extragerea automată a informațiilor."
                        ),
                        product_url,
                        primary_button(
                            "Extrage informațiile",
                            extract_information,
                            ft.Icons.AUTO_AWESOME,
                            True
                        ),
                        extracted_info,
                        name,
                        image_url,
                        price,
                        description,
                        primary_button(
                            "Salvează produsul",
                            submit,
                            ft.Icons.CHECK,
                            True
                        )
                    ],
                    spacing=12,
                    scroll=ft.ScrollMode.AUTO
                )
            )
        )

        page.update()

    def remove_product(product_id, user, wishlist_id):
        try:
            delete_product(product_id, user["id"])
            show_message("Produs șters.")
            show_wishlist(user, wishlist_id)

        except Exception as ex:
            print("Eroare ștergere:", repr(ex))
            show_message("Nu am putut șterge produsul.")

    # --------------------------------------------------
    # DISTRIBUIRE
    # --------------------------------------------------

    def show_share_code(user, wishlist_id=None):
        apply_theme()
        page.clean()

        c = colors()

        if wishlist_id is None:
            wishlist_id = current_wishlist_id

        token = get_share_token(user["id"])

        page.add(
            page_container(
                ft.Column(
                    [
                        screen_header(
                            "Distribuie",
                            lambda e: (
                                show_wishlist(user, wishlist_id)
                                if wishlist_id
                                else show_home(user)
                            )
                        ),
                        ft.Container(height=20),
                        ft.Icon(
                            ft.Icons.SHARE,
                            size=55,
                            color=PINK
                        ),
                        title_text("Invită-ți prietenii", 23),
                        secondary_text(
                            "Trimite codul de mai jos prietenilor tăi. "
                            "Aceștia îl pot introduce în aplicație "
                            "pentru a vedea wishlist-ul tău."
                        ),
                        ft.Container(
                            padding=20,
                            border_radius=14,
                            bgcolor=c["surface"],
                            border=ft.Border.all(1, c["border"]),
                            content=ft.Column(
                                [
                                    secondary_text("CODUL TĂU"),
                                    ft.Text(
                                        token or "",
                                        size=20,
                                        weight=ft.FontWeight.BOLD,
                                        color=PINK,
                                        selectable=True,
                                        text_align=ft.TextAlign.CENTER
                                    )
                                ],
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                spacing=10
                            )
                        ),
                        primary_button(
                            "Înapoi",
                            lambda e: (
                                show_wishlist(user, wishlist_id)
                                if wishlist_id
                                else show_home(user)
                            ),
                            ft.Icons.ARROW_BACK,
                            True
                        )
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=15
                )
            )
        )

        page.update()

    # --------------------------------------------------
    # ACCES WISHLIST PRIETEN
    # --------------------------------------------------

    def show_enter_share_code(e=None):
        apply_theme()
        page.clean()

        token_field = ft.TextField(
            label="Introdu codul primit",
            filled=True,
            border_radius=10
        )

        def submit(e):
            token = (token_field.value or "").strip()

            if not token:
                show_message("Introdu codul primit de la prieten.")
                return

            owner = get_user_by_share_token(token)

            if not owner:
                show_message("Cod invalid. Verifică și încearcă din nou.")
                return

            if owner["id"] == current_user["id"]:
                show_message("Acesta este propriul tău wishlist.")
                show_home(current_user)
                return

            show_friend_wishlist(owner, current_user)

        page.add(
            page_container(
                ft.Column(
                    [
                        screen_header(
                            "Wishlist prieteni",
                            lambda e: show_home(current_user)
                        ),
                        ft.Container(height=20),
                        ft.Icon(
                            ft.Icons.GROUP_OUTLINED,
                            size=55,
                            color=PINK
                        ),
                        title_text("Descoperă dorințele prietenilor", 21),
                        secondary_text(
                            "Introdu codul de distribuire primit "
                            "de la un prieten."
                        ),
                        token_field,
                        primary_button(
                            "Accesează wishlist-ul",
                            submit,
                            ft.Icons.ARROW_FORWARD,
                            True
                        )
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=15
                )
            )
        )

        page.update()

    # --------------------------------------------------
    # WISHLIST PRIETEN
    # --------------------------------------------------

    def show_friend_wishlist(owner, viewer):
        apply_theme()
        page.clean()

        c = colors()

        products = get_products_for_viewer(
            owner["id"],
            viewer["id"]
        )

        controls = [
            screen_header(
                f"Wishlist-ul lui {owner['name']}",
                lambda e: show_home(viewer)
            ),
            secondary_text("Vezi ce cadouri își dorește!")
        ]

        if not products:
            controls.append(
                ft.Container(
                    padding=30,
                    alignment=ft.Alignment.CENTER,
                    content=secondary_text(
                        "Acest wishlist este momentan gol."
                    )
                )
            )

        for product in products:
            product_id = product["id"]
            interactions = product["interactions"]

            card_controls = [
                ft.Text(
                    product["name"],
                    size=17,
                    weight=ft.FontWeight.BOLD,
                    color=c["text"]
                )
            ]

            if product["image_url"]:
                card_controls.append(
                    ft.Image(
                        src=product["image_url"],
                        width=200,
                        height=180,
                        fit=ft.BoxFit.CONTAIN
                    )
                )

            if product.get("price"):
                card_controls.append(
                    ft.Text(
                        product["price"],
                        size=17,
                        weight=ft.FontWeight.BOLD,
                        color=PINK
                    )
                )

            if product.get("description"):
                card_controls.append(
                    ft.Text(
                        product["description"],
                        size=13,
                        color=c["secondary"]
                    )
                )

            if product["product_url"] and product["product_url"].strip():
                card_controls.append(
                    ft.Button(
                        "Mergi la magazin",
                        icon=ft.Icons.OPEN_IN_NEW,
                        action=ft.OpenUrl(
                            product["product_url"],
                            target=ft.UrlTarget.BLANK
                        )
                    )
                )

            bought = [
                item for item in interactions
                if item["status"] == "bought"
            ]

            planned = [
                item for item in interactions
                if item["status"] == "planned"
            ]

            if bought:
                buyer = bought[0]
                card_controls.append(
                    ft.Text(
                        f"DEJA CUMPĂRAT DE {buyer['name'].upper()}",
                        size=14,
                        color=ft.Colors.RED,
                        weight=ft.FontWeight.BOLD
                    )
                )

            elif planned:
                card_controls.append(
                    ft.Text(
                        "Urmează să-l cumpere: "
                        + ", ".join(item["name"] for item in planned),
                        color=c["secondary"]
                    )
                )

            my_status = next(
                (
                    item["status"]
                    for item in interactions
                    if item["username"] == viewer["username"]
                ),
                None
            )

            if bought and bought[0]["username"] == viewer["username"]:
                card_controls.append(
                    secondary_text("Tu ai marcat acest produs ca fiind cumpărat.")
                )

            elif not bought:
                if my_status == "planned":
                    card_controls.append(
                        secondary_text("Ai ales deja să cumperi acest produs.")
                    )

                card_controls.append(
                    ft.Column(
                        [
                            primary_button(
                                "Urmează să-l cumpăr",
                                lambda e, pid=product_id:
                                change_product_status(
                                    pid, viewer, owner, "planned"
                                ),
                                ft.Icons.CALENDAR_TODAY,
                                True
                            ),
                            ft.OutlinedButton(
                                "L-am cumpărat deja",
                                icon=ft.Icons.CHECK,
                                on_click=lambda e, pid=product_id:
                                change_product_status(
                                    pid, viewer, owner, "bought"
                                )
                            ),
                            ft.TextButton(
                                "Anulează alegerea",
                                on_click=lambda e, pid=product_id:
                                cancel_product_status(
                                    pid, viewer, owner
                                )
                            )
                        ],
                        spacing=5
                    )
                )

            controls.append(
                ft.Container(
                    padding=14,
                    border_radius=14,
                    bgcolor=c["surface"],
                    border=ft.Border.all(1, c["border"]),
                    content=ft.Column(
                        card_controls,
                        spacing=9
                    )
                )
            )

        page.add(
            page_container(
                ft.Column(
                    controls,
                    spacing=12,
                    scroll=ft.ScrollMode.AUTO
                )
            )
        )

        page.update()

    # --------------------------------------------------
    # INTERACTIUNI PRODUSE PRIETENI
    # --------------------------------------------------

    def change_product_status(product_id, viewer, owner, status):
        try:
            set_product_status(
                product_id,
                viewer["id"],
                status
            )

            show_message("Alegerea ta a fost salvată!")
            show_friend_wishlist(owner, viewer)

        except Exception as ex:
            print("Eroare actualizare stare:", repr(ex))
            show_message(str(ex))

    def cancel_product_status(product_id, viewer, owner):
        try:
            remove_product_status(
                product_id,
                viewer["id"]
            )

            show_message("Alegerea ta a fost anulată.")
            show_friend_wishlist(owner, viewer)

        except Exception as ex:
            print("Eroare anulare:", repr(ex))
            show_message("Nu am putut anula alegerea.")

    # --------------------------------------------------
    # PORNIRE
    # --------------------------------------------------

    apply_theme()
    show_login()


ft.run(main)

import os
import sys
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QIcon
from db import run_query
from product import PRODUCT_SQL, price_html, card_style, get_product_pixmap, ProductManager
from orders import OrdersManager

class AppWindow(QMainWindow):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.role = self.user['role_name']
        self.sort_asc = True
        self.resize(900, 600)
        self.setWindowTitle(f"Магазин Книг    {self.role.upper()}")

        if os.path.exists("img1.png"):
            self.setWindowIcon(QIcon("img1.png"))

        self.tabs = QTabWidget()
        self.setCentralWidget(self.tabs)
        self.menu_tab = QWidget()
        self.tabs.addTab(self.menu_tab, 'Меню товаров')
        self.setup_menu()

    def logout(self):
        os.execl(sys.executable, sys.executable, *sys.argv)

    def add_btn(self, text, func, layout):
        btn = QPushButton(text)
        btn.clicked.connect(func)
        layout.addWidget(btn)
        return btn

    def setup_menu(self):
        layout = QVBoxLayout(self.menu_tab)
        admin_layout = QHBoxLayout()

        exit_btn = self.menuBar().addAction("Выйти")
        exit_btn.triggered.connect(self.logout)

        if self.role == 'admin':
            self.add_btn('Добавить книгу', lambda: ProductManager.add_product(self), admin_layout)
            self.add_btn('Удалить книгу', lambda: ProductManager.delete_product(self), admin_layout)
            self.add_btn('Изменить цену/остаток', lambda: ProductManager.change_product(self), admin_layout)
        if self.role in ['admin', 'manager']:
            self.add_btn('Управление заказами', lambda: OrdersManager.manage_orders(self), admin_layout)

        layout.addLayout(admin_layout)

        self.search = None
        self.supplier_cb = None
        self.sort_btn = None
        if self.role != 'client':
            filt = QHBoxLayout()
            self.search = QLineEdit()
            self.search.setPlaceholderText("Поиск...")
            self.search.textChanged.connect(self.load_product)

            self.supplier_cb = QComboBox()
            self.supplier_cb.addItem('Все поставщики', None)

            for s in run_query("SELECT supplier_id, name FROM Suppliers", fetch='all') or []:
                self.supplier_cb.addItem(s['name'], s['supplier_id'])

            self.supplier_cb.currentIndexChanged.connect(self.load_product)

            self.sort_btn = QPushButton("Склад: По возрастанию")
            self.sort_btn.clicked.connect(self.toggle_sort)

            filt.addWidget(QLabel('Поиск:'))
            filt.addWidget(self.search)
            filt.addWidget(QLabel('Поставщик:'))
            filt.addWidget(self.supplier_cb)
            filt.addWidget(self.sort_btn)
            layout.addLayout(filt)

        scroll = QScrollArea(widgetResizable=True)
        self.grid_w = QWidget()
        self.grid = QGridLayout(self.grid_w)
        scroll.setWidget(self.grid_w)
        layout.addWidget(scroll)
        self.load_product()

    def toggle_sort(self):
        if not self.sort_btn:
            return
        self.sort_asc = not self.sort_asc
        self.sort_btn.setText(f"Склад: {'По возрастанию' if self.sort_asc else 'По убыванию'}")
        self.load_product()

    def load_product(self):
        for i in reversed(range(self.grid.count())):
            self.grid.itemAt(i).widget().setParent(None)

        products = run_query(PRODUCT_SQL, fetch='all') or []
        search = self.search.text().strip().lower() if self.search else ''
        sup_id = self.supplier_cb.currentData() if self.supplier_cb else None

        filtered = []
        for p in products:
            if sup_id and p.get('supplier_id') != sup_id:
                continue
            if search:
                text = ' '.join(str(p.get(k) or '') for k in (
                    'name', 'category', 'manufacture'
                )).lower()
                if search not in text:
                    continue
            filtered.append(p)

        if self.role != 'client':
            filtered.sort(key=lambda x: int(x.get('quantity') or 0), reverse=not self.sort_asc)

        for i, p in enumerate(filtered):
            card = QFrame()
            card.setStyleSheet(card_style(p['quantity'], p['discount']))
            card.setFixedHeight(120)
            h = QHBoxLayout(card)

            img_lbl = QLabel()
            img_lbl.setPixmap(get_product_pixmap(p.get('image_path')))
            img_lbl.setFixedSize(80, 80)

            info = QLabel(
                f"<span style='font-size:14px;'><b>{p['name']}</b></span><br>"
                f"Категория: {p.get('category') or '-'} | Изготовитель: {p.get('manufacture') or '-'}<br>"
                f"Наличие: <b>{p['quantity']} {p['unit']}</b><br>"
                f"Цена: {price_html(p['price'], p['discount'])}"
            )

            discount_box = QLabel(f"Скидка\n{float(p.get('discount') or 0):.0f}%")
            discount_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
            discount_box.setFixedSize(80, 50)
            discount_box.setStyleSheet(
                "background-color: #1E90FF; border: 1px solid #00008B; "
                "border-radius: 6px; font-weight: bold; color: #00008B;"
            )

            h.addWidget(img_lbl)
            h.addWidget(info)
            h.addStretch()
            h.addWidget(discount_box)
            self.grid.addWidget(card, i, 0)
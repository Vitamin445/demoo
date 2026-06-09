from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt
from db import run_query

class OrdersManager:
    @staticmethod
    def manage_orders(parent_window):
        d = QDialog(parent_window)
        d.setWindowTitle("Управление заказами")
        d.resize(700, 450)

        lay = QVBoxLayout(d)

        db_statuses = run_query("SELECT status_id, name FROM Status", fetch='all') or []
        status_map = {s['name']: s['status_id'] for s in db_statuses}

        filter_options = ["Все"] + [s['name'] for s in db_statuses]
        cb = QComboBox()
        cb.addItems(filter_options)

        top = QHBoxLayout()
        top.addWidget(QLabel("<b>Фильтр по статусу заказа:</b>"))
        top.addWidget(cb)
        if parent_window.role == 'admin':
            add_order_btn = QPushButton("Добавить заказ")
            top.addWidget(add_order_btn)
        lay.addLayout(top)
        lst = QListWidget()
        lay.addWidget(lst)

        def load():
            lst.clear()
            sql = """
                  SELECT o.order_id, \
                         o.status_id, \
                         o.address, \
                         o.order_date,
                         u.last_name, \
                         u.first_name, \
                         s.name as status_name
                  FROM Orders o
                           LEFT JOIN Users u ON o.user_id = u.user_id
                           INNER JOIN Status s ON o.status_id = s.status_id
                  ORDER BY o.order_id DESC \
                  """
            for r in run_query(sql, fetch='all') or []:
                if cb.currentText() != "Все" and r['status_name'] != cb.currentText():
                    continue

                buyer = f"{r.get('last_name') or ''} {r.get('first_name') or ''}".strip() or "Гость"
                item_text = f"Заказ #{r['order_id']} от {str(r['order_date'])} | Клиент: {buyer} | Статус: [{r['status_name']}]"
                item = QListWidgetItem(item_text)
                item.setData(Qt.ItemDataRole.UserRole, r)
                lst.addItem(item)

        def change(item):
            if parent_window.role != 'admin':
                QMessageBox.warning(d, "Отказ", "Изменять статус заказов может только Администратор!")
                return

            order_data = item.data(Qt.ItemDataRole.UserRole)
            current_status_name = order_data['status_name']
            statuses_list = [s['name'] for s in db_statuses]

            try:
                current_idx = statuses_list.index(current_status_name)
            except ValueError:
                current_idx = 0

            res, ok = QInputDialog.getItem(d, "Изменение статуса",
                                           f"Новый статус для заказа #{order_data['order_id']}:", statuses_list,
                                           current_idx, False)
            if ok and res:
                run_query(
                    "UPDATE Orders SET status_id=%s WHERE order_id=%s",
                    (status_map[res], order_data['order_id']),
                )
                QMessageBox.information(d, "Успешно", "Статус заказа обновлен")
                load()

        def add_order():
            if parent_window.role != 'admin':
                QMessageBox.warning(d, "Отказ", "Добавлять заказы может только Администратор!")
                return

            clients = run_query(
                """
                SELECT u.user_id, u.username, u.last_name, u.first_name
                FROM Users u
                         INNER JOIN Roles r ON r.role_id = u.role_id
                WHERE r.role_name = 'client'
                ORDER BY u.last_name, u.first_name, u.username
                """,
                fetch='all',
            ) or []
            products = run_query(
                "SELECT product_id, name, quantity FROM Products WHERE quantity > 0 ORDER BY name",
                fetch='all',
            ) or []

            if not clients:
                QMessageBox.warning(d, "Ошибка", "Нет клиентов для оформления заказа")
                return
            if not products:
                QMessageBox.warning(d, "Ошибка", "Нет Книг в наличии")
                return
            if not db_statuses:
                QMessageBox.warning(d, "Ошибка", "Нет статусов заказа")
                return

            client_items = {}
            for client in clients:
                full_name = f"{client.get('last_name') or ''} {client.get('first_name') or ''}".strip()
                label = f"{full_name or client['username']} (ID {client['user_id']})"
                client_items[label] = client

            product_items = {}
            for product in products:
                label = f"{product['name']} - остаток {product['quantity']} шт. (ID {product['product_id']})"
                product_items[label] = product

            client_label, ok = QInputDialog.getItem(
                d, "Добавить заказ", "Клиент:", list(client_items.keys()), 0, False
            )
            if not ok or not client_label:
                return

            product_label, ok = QInputDialog.getItem(
                d, "Добавить заказ", "Товар:", list(product_items.keys()), 0, False
            )
            if not ok or not product_label:
                return

            product = product_items[product_label]
            qty, ok = QInputDialog.getInt(
                d, "Добавить заказ", "Количество:", 1, 1, int(product['quantity'])
            )
            if not ok:
                return

            address, ok = QInputDialog.getText(d, "Добавить заказ", "Адрес доставки:", text="-")
            if not ok:
                return
            address = address.strip() or "-"

            statuses_list = [s['name'] for s in db_statuses]
            default_status = status_map.get("Новый", db_statuses[0]['status_id'])
            default_idx = next(
                (i for i, s in enumerate(db_statuses) if s['status_id'] == default_status),
                0,
            )
            status_name, ok = QInputDialog.getItem(
                d, "Добавить заказ", "Статус:", statuses_list, default_idx, False
            )
            if not ok or not status_name:
                return

            order_id = run_query(
                "INSERT INTO Orders (user_id, status_id, address, order_date) VALUES (%s, %s, %s, CURDATE())",
                (client_items[client_label]['user_id'], status_map[status_name], address),
            )
            run_query(
                "INSERT INTO OrderItems (order_id, product_id, quantity) VALUES (%s, %s, %s)",
                (order_id, product['product_id'], qty),
            )
            run_query(
                "UPDATE Products SET quantity = quantity - %s WHERE product_id = %s",
                (qty, product['product_id']),
            )

            QMessageBox.information(d, "Успешно", f"Заказ #{order_id} добавлен")
            parent_window.load_product()
            load()

        cb.currentTextChanged.connect(load)
        lst.itemDoubleClicked.connect(change)
        if parent_window.role == 'admin':
            add_order_btn.clicked.connect(add_order)
        load()
        d.exec()
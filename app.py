import streamlit as st
import sqlite3
import pandas as pd
from random import choice, randint
import os
import datetime
import plotly.express as px

# ------------------------- НАСТРОЙКА СТРАНИЦЫ (МОБИЛЬНАЯ АДАПТАЦИЯ) -------------------------
st.set_page_config(
    page_title="🧁 Кондитерская",
    page_icon="🧁",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Стили с адаптацией под мобильные устройства
st.markdown("""
<style>
    .main { background-color: #FFF8F0; }
    .stButton button { 
        background-color: #8B5A2B; 
        color: white; 
        border-radius: 8px; 
        font-weight: bold;
        width: 100%;
        padding: 10px;
        font-size: 14px;
    }
    .stButton button:hover { background-color: #6d4620; color: white; }
    h1, h2, h3 { color: #8B5A2B; }
    .css-1aumxhk { background-color: #FFF8F0; }
    .stDataFrame { border-radius: 10px; overflow: hidden; }

    .metric-card { 
        background: white; 
        padding: 12px; 
        border-radius: 10px; 
        text-align: center; 
        box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        margin: 5px 0;
    }
    .metric-card h3 { font-size: 14px; margin: 0; color: #8B7355; }
    .metric-card h2 { font-size: 18px; margin: 5px 0; color: #4A3728; }

    .download-card { 
        background: white; 
        padding: 20px; 
        border-radius: 16px; 
        text-align: center; 
        box-shadow: 0 8px 40px rgba(139,90,43,0.15);
        margin: 10px 0;
    }
    .feature-tag { 
        background: #FFF8F0; 
        padding: 4px 12px; 
        border-radius: 20px; 
        display: inline-block; 
        margin: 3px;
        font-size: 12px;
    }

    .filter-row { 
        display: flex; 
        flex-wrap: wrap; 
        gap: 8px; 
        align-items: center; 
        margin-bottom: 10px; 
        background: white;
        padding: 12px;
        border-radius: 10px;
    }
    .filter-row select { 
        padding: 6px 10px; 
        border: 1px solid #DEB887; 
        border-radius: 6px; 
        background: #FFFCF8; 
        font-size: 12px;
        width: 100%;
        min-width: 80px;
    }
    .filter-row label { 
        font-size: 12px; 
        color: #8B7355; 
        font-weight: 600; 
        margin-right: 3px;
        white-space: nowrap;
    }
    .filter-group {
        flex: 1;
        min-width: 100px;
    }

    .table-container { 
        background: white; 
        border-radius: 10px; 
        overflow: hidden; 
        overflow-x: auto;
        margin: 10px 0;
        padding: 5px;
    }
    table { 
        width: 100%; 
        border-collapse: collapse; 
        font-size: 11px; 
        min-width: 600px;
    }
    table th { 
        background: #8B5A2B; 
        color: #FFF8F0; 
        padding: 6px 8px; 
        text-align: left; 
        font-weight: 600;
        font-size: 11px;
    }
    table td { 
        padding: 5px 8px; 
        border-bottom: 1px solid #F5EDE5;
        font-size: 11px;
    }
    table tr:hover td { background: #FFF8F0; }

    .action-row {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        align-items: center;
        background: white;
        padding: 10px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .action-row .stButton {
        flex: 1;
        min-width: 80px;
    }

    .menu-row {
        display: flex;
        flex-wrap: wrap;
        gap: 5px;
        background: white;
        padding: 8px;
        border-radius: 10px;
        margin-bottom: 10px;
    }
    .menu-row .stButton {
        flex: 1;
        min-width: 60px;
    }
    .menu-row .stButton button {
        font-size: 11px;
        padding: 6px 8px;
    }

    @media (max-width: 768px) {
        .metric-card h3 { font-size: 12px; }
        .metric-card h2 { font-size: 16px; }
        .filter-row { flex-direction: column; align-items: stretch; }
        .filter-group { min-width: 100%; }
        .action-row { flex-direction: column; align-items: stretch; }
        .menu-row .stButton { flex: 1; min-width: 45px; }
        .menu-row .stButton button { font-size: 10px; padding: 5px 4px; }
        table { font-size: 10px; min-width: 400px; }
        table th, table td { padding: 4px 5px; font-size: 10px; }
        .download-card { padding: 15px; }
        .download-card h2 { font-size: 18px; }
        .stButton button { font-size: 12px; padding: 8px; }
    }

    @media (max-width: 480px) {
        .metric-card h3 { font-size: 10px; }
        .metric-card h2 { font-size: 14px; }
        table { font-size: 9px; min-width: 300px; }
        table th, table td { padding: 3px 4px; font-size: 9px; }
        .menu-row .stButton button { font-size: 8px; padding: 4px 3px; }
        .stButton button { font-size: 11px; padding: 6px; }
        .filter-row select { font-size: 11px; }
    }
</style>
""", unsafe_allow_html=True)

# ------------------------- БАЗА ДАННЫХ -------------------------
DB_NAME = 'confectionery.db'


def init_db():
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        print("🗑️ Старая база удалена")

    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT,
            password TEXT,
            role TEXT
        )
    ''')

    cur.execute("INSERT INTO users (login, password, role) VALUES ('Adm', '12345', 'admin')")
    cur.execute("INSERT INTO users (login, password, role) VALUES ('Men', '1234', 'manager')")

    cur.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            product_category TEXT,
            product_name TEXT,
            quantity INTEGER,
            price REAL,
            payment_type TEXT,
            status TEXT,
            cashier TEXT,
            description TEXT,
            drinks TEXT,
            breakfast TEXT
        )
    ''')

    categories = ['Торты', 'Пирожные', 'Печенье', 'Капкейки', 'Макаруны', 'Эклеры', 'Выпечка', 'Салаты', 'Первые блюда',
                  'Гарниры', 'Напитки']
    products = {
        'Торты': ['Наполеон', 'Прага', 'Медовик', 'Киевский', 'Панчо', 'Сметанник', 'Чизкейк', 'Тирамису'],
        'Пирожные': ['Эклер', 'Корзинка', 'Картошка', 'Заварное', 'Безе', 'Корзиночка', 'Наполеонка', 'Трубочка'],
        'Печенье': ['Овсяное', 'Юбилейное', 'Песочное', 'Имбирное', 'Курабье', 'Макадамс', 'Шоколадное', 'Ореховое'],
        'Капкейки': ['Ванильный', 'Шоколадный', 'Клубничный', 'Карамельный', 'Фисташковый', 'Малиновый', 'Лимонный',
                     'Банановый'],
        'Макаруны': ['Малиновый', 'Фисташковый', 'Шоколадный', 'Ванильный', 'Лимонный', 'Карамельный', 'Лавандовый',
                     'Розовый'],
        'Эклеры': ['Шоколадный', 'Кофейный', 'Карамельный', 'Ванильный', 'Фисташковый', 'Малиновый', 'Клубничный',
                   'Лимонный'],
        'Выпечка': ['Булочка с маком', 'Булочка с яблоком', 'Круассан', 'Синнабон', 'Пончик', 'Пирожок с вишней',
                    'Рогалик', 'Слойка с творогом'],
        'Салаты': ['Цезарь с курицей', 'Сельдь под шубой', 'Оливье', 'Греческий', 'Витаминный', 'Крабовый', 'Мимоза',
                   'Столичный'],
        'Первые блюда': ['Борщ с курицей', 'Рассольник', 'Солянка', 'Суп грибной', 'Уха', 'Харчо', 'Щи', 'Сырный суп'],
        'Гарниры': ['Рис отварной', 'Пюре картофельное', 'Гречка', 'Макароны', 'Овощи на пару', 'Картофель фри',
                    'Рагу овощное', 'Кускус'],
        'Напитки': ['Чай', 'Кофе', 'Компот', 'Морс', 'Кола', 'Сок', 'Лимонад', 'Какао']
    }
    payment_types = ['Наличные', 'Безналичные']
    statuses = ['Завершен', 'Отменен', 'Ожидает', 'Готовится']
    cashiers = ['Вольк А.С.', 'Иванова М.А.', 'Петрова С.В.', 'Сидорова Е.Н.', 'Козлова О.Д.', 'Морозова А.И.']
    descriptions = ['Домашняя выпечка', 'Классические блюда', 'Диетическое меню', 'Детское меню', 'Бизнес-ланч',
                    'Фирменное блюдо', 'Сезонное предложение', 'Новинка']
    drinks_list = ['Чай', 'Кофе', 'Компот из сухофруктов', 'Морс клюквенный', 'Сок апельсиновый', 'Кола', 'Лимонад',
                   'Какао']
    breakfast_options = ['Круассан с джемом', 'Бутерброд с сыром', 'Овсяная каша', 'Яичница', 'Блины со сметаной',
                         'Сырники', 'Гренки', 'Мюсли с йогуртом']

    sample = []
    for i in range(100):
        year = choice([2024, 2025, 2026])
        month = randint(1, 12)
        day = randint(1, 28)
        date = f"{year}-{month:02d}-{day:02d}"
        category = choice(categories)
        product = choice(products.get(category, ['Блюдо']))
        quantity = randint(1, 20)
        price = randint(50, 800)
        payment = choice(payment_types)
        status = choice(statuses)
        cashier = choice(cashiers)
        description = choice(descriptions)
        drink = choice(drinks_list)
        breakfast = choice(breakfast_options) if category in ['Первые блюда', 'Гарниры', 'Выпечка',
                                                              'Салаты'] else "Без завтрака"
        sample.append(
            (date, category, product, quantity, price, payment, status, cashier, description, drink, breakfast))

    cur.executemany('''
        INSERT INTO sales (date, product_category, product_name, quantity, price, payment_type, 
                          status, cashier, description, drinks, breakfast) 
        VALUES (?,?,?,?,?,?,?,?,?,?,?)
    ''', sample)
    conn.commit()
    conn.close()
    print(f"✅ Добавлено {len(sample)} записей в базу данных (100 записей, ID 1-100)")


init_db()


# ------------------------- ФУНКЦИИ -------------------------
def get_sales_data():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM sales", conn)
    conn.close()
    return df


def check_login(login, password):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE login=? AND password=?", (login, password))
    user = cur.fetchone()
    conn.close()
    return user


def add_sale(data):
    try:
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute('''
            INSERT INTO sales (date, product_category, product_name, quantity, price, payment_type, 
                              status, cashier, description, drinks, breakfast)
            VALUES (?,?,?,?,?,?,?,?,?,?,?)
        ''', data)
        conn.commit()
        conn.close()
        return True
    except:
        return False


def delete_sale(sale_id):
    try:
        conn = sqlite3.connect(DB_NAME)
        cur = conn.cursor()
        cur.execute("DELETE FROM sales WHERE id=?", (sale_id,))
        conn.commit()
        conn.close()
        return True
    except:
        return False


# ------------------------- СТРАНИЦА ВХОДА -------------------------
def login_page():
    st.title("🧁 КОНДИТЕРСКАЯ")
    st.markdown("---")

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("### Вход в систему")

        with st.form("login_form"):
            login = st.text_input("Логин", placeholder="Введите логин")
            password = st.text_input("Пароль", type="password", placeholder="Введите пароль")
            submitted = st.form_submit_button("🍰 ВОЙТИ", use_container_width=True)

            if submitted:
                if login and password:
                    user = check_login(login, password)
                    if user:
                        st.session_state.user = login
                        st.session_state.role = user[3]
                        st.rerun()
                    else:
                        st.error("❌ Неверный логин или пароль!")
                else:
                    st.warning("⚠️ Введите логин и пароль!")


# ------------------------- ОСНОВНОЕ МЕНЮ -------------------------
def main_page():
    st.markdown("---")

    col1, col2, col3 = st.columns([1, 3, 1])
    with col1:
        st.markdown("### 🧁")
    with col2:
        st.markdown("### КОНДИТЕРСКАЯ")
    with col3:
        st.markdown(f"👤 {st.session_state.user}")

    st.markdown('<div class="menu-row">', unsafe_allow_html=True)
    menu_cols = st.columns(4)

    with menu_cols[0]:
        if st.button("🏠 Главная", use_container_width=True, key="menu_home"):
            st.session_state.page = "home"
            st.rerun()

    with menu_cols[1]:
        if st.button("📊 Отчёты", use_container_width=True, key="menu_reports"):
            st.session_state.page = "reports"
            st.rerun()

    with menu_cols[2]:
        if st.button("💿 Приложения", use_container_width=True, key="menu_apps"):
            st.session_state.page = "downloads"
            st.rerun()

    with menu_cols[3]:
        if st.button("🚪 Выйти", use_container_width=True, key="menu_logout"):
            del st.session_state.user
            del st.session_state.role
            if 'page' in st.session_state:
                del st.session_state.page
            st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("---")

    page = st.session_state.get('page', 'home')

    if page == "home":
        show_main()
    elif page == "reports":
        show_reports()
    elif page == "add":
        show_add_sale()
    elif page == "downloads":
        show_downloads()
    else:
        show_main()


# ------------------------- ГЛАВНАЯ СТРАНИЦА -------------------------
def show_main():
    st.title("🏠 Главная")
    st.markdown("---")

    df = get_sales_data()
    df['revenue'] = df['quantity'] * df['price']

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f'<div class="metric-card"><h3>📊 Продаж</h3><h2>{len(df)}</h2></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="metric-card"><h3>💰 Выручка</h3><h2>{df["revenue"].sum():,.0f} ₽</h2></div>',
                    unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="metric-card"><h3>📦 Товаров</h3><h2>{int(df["quantity"].sum())}</h2></div>',
                    unsafe_allow_html=True)
        avg = df['revenue'].sum() / len(df) if len(df) > 0 else 0
        st.markdown(f'<div class="metric-card"><h3>📈 Средний чек</h3><h2>{avg:,.0f} ₽</h2></div>',
                    unsafe_allow_html=True)

    st.markdown("---")

    # ========== ФИЛЬТРЫ ==========
    if "status_value" not in st.session_state:
        st.session_state.status_value = "Все"
    if "category_value" not in st.session_state:
        st.session_state.category_value = "Все"
    if "cashier_value" not in st.session_state:
        st.session_state.cashier_value = "Все"
    if "payment_value" not in st.session_state:
        st.session_state.payment_value = "Все"

    st.markdown('<div class="filter-row">', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        new_status = st.selectbox(
            "Статус",
            ['Все', 'Завершен', 'Отменен', 'Ожидает', 'Готовится'],
            index=['Все', 'Завершен', 'Отменен', 'Ожидает', 'Готовится'].index(st.session_state.status_value),
            key="status_select"
        )
        if new_status != st.session_state.status_value:
            st.session_state.status_value = new_status
            st.rerun()

        new_category = st.selectbox(
            "Категория",
            ['Все', 'Торты', 'Пирожные', 'Печенье', 'Капкейки', 'Макаруны', 'Эклеры', 'Выпечка', 'Салаты',
             'Первые блюда', 'Гарниры', 'Напитки'],
            index=['Все', 'Торты', 'Пирожные', 'Печенье', 'Капкейки', 'Макаруны', 'Эклеры', 'Выпечка', 'Салаты',
                   'Первые блюда', 'Гарниры', 'Напитки'].index(st.session_state.category_value),
            key="category_select"
        )
        if new_category != st.session_state.category_value:
            st.session_state.category_value = new_category
            st.rerun()

    with col2:
        cashier_list = ['Все'] + list(df['cashier'].unique())
        new_cashier = st.selectbox(
            "Кассир",
            cashier_list,
            index=cashier_list.index(
                st.session_state.cashier_value) if st.session_state.cashier_value in cashier_list else 0,
            key="cashier_select"
        )
        if new_cashier != st.session_state.cashier_value:
            st.session_state.cashier_value = new_cashier
            st.rerun()

        new_payment = st.selectbox(
            "Тип оплаты",
            ['Все', 'Наличные', 'Безналичные'],
            index=['Все', 'Наличные', 'Безналичные'].index(st.session_state.payment_value),
            key="payment_select"
        )
        if new_payment != st.session_state.payment_value:
            st.session_state.payment_value = new_payment
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # Кнопки действий (без поля ввода ID)
    st.markdown('<div class="action-row">', unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        if st.button("➕ Добавить", key="add_btn_main", use_container_width=True):
            st.session_state.page = "add"
            st.rerun()

    with col2:
        if st.button("🗑️ Удалить", key="delete_btn_main", use_container_width=True):
            # Показываем диалог для ввода ID
            st.session_state.show_delete_dialog = True

        # Если диалог активен - показываем его
        if st.session_state.get("show_delete_dialog", False):
            st.markdown("---")
            st.warning("⚠️ Введите ID записи для удаления")

            col_del1, col_del2, col_del3 = st.columns([1, 1, 1])
            with col_del1:
                delete_id = st.number_input("ID", min_value=1, step=1, key="delete_id_dialog",
                                            label_visibility="collapsed")
            with col_del2:
                if st.button("✅ Удалить", key="confirm_delete"):
                    if delete_id:
                        if delete_sale(delete_id):
                            st.success(f"✅ Запись #{delete_id} удалена!")
                            st.session_state.show_delete_dialog = False
                            st.rerun()
                        else:
                            st.error("❌ Ошибка при удалении!")
                    else:
                        st.warning("⚠️ Введите ID!")
            with col_del3:
                if st.button("❌ Отмена", key="cancel_delete"):
                    st.session_state.show_delete_dialog = False
                    st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # Применяем фильтры
    filtered_df = df.copy()
    if st.session_state.status_value != 'Все':
        filtered_df = filtered_df[filtered_df['status'] == st.session_state.status_value]
    if st.session_state.category_value != 'Все':
        filtered_df = filtered_df[filtered_df['product_category'] == st.session_state.category_value]
    if st.session_state.cashier_value != 'Все':
        filtered_df = filtered_df[filtered_df['cashier'] == st.session_state.cashier_value]
    if st.session_state.payment_value != 'Все':
        filtered_df = filtered_df[filtered_df['payment_type'] == st.session_state.payment_value]

    st.subheader("📋 Продажи")
    display_cols = ['id', 'date', 'cashier', 'product_name', 'quantity', 'price', 'payment_type', 'status']
    st.dataframe(filtered_df[display_cols], use_container_width=True, hide_index=True)
    st.caption(f"📊 Найдено записей: {len(filtered_df)}")


# ------------------------- ОТЧЁТЫ -------------------------
def show_reports():
    st.title("📊 Отчёты")
    st.markdown("---")

    report_type = st.selectbox(
        "Выберите отчёт",
        ["По категориям", "По статусам", "По кассирам", "ABC/XYZ анализ", "По месяцам"]
    )

    df = get_sales_data()
    df['revenue'] = df['quantity'] * df['price']
    total_revenue = df['revenue'].sum()

    if report_type == "По категориям":
        st.subheader("📊 Отчёт по категориям")
        cat_data = df.groupby('product_category').agg({
            'quantity': 'sum',
            'revenue': 'sum'
        }).sort_values('revenue', ascending=False)
        cat_data['share'] = (cat_data['revenue'] / total_revenue * 100).round(2)
        st.dataframe(cat_data, use_container_width=True)
        fig = px.bar(cat_data.reset_index(), x='product_category', y='revenue', title="Выручка по категориям",
                     color='revenue')
        fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)

    elif report_type == "По статусам":
        st.subheader("📋 Отчёт по статусам")
        status_data = df.groupby('status').agg({
            'quantity': 'sum',
            'revenue': 'sum'
        }).sort_values('revenue', ascending=False)
        status_data['share'] = (status_data['revenue'] / total_revenue * 100).round(2)
        st.dataframe(status_data, use_container_width=True)
        fig = px.pie(status_data.reset_index(), values='revenue', names='status', title="Распределение по статусам")
        fig.update_layout(height=350, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)

    elif report_type == "По кассирам":
        st.subheader("👨‍🍳 Отчёт по кассирам")
        cashier_data = df.groupby('cashier').agg({
            'quantity': 'sum',
            'revenue': 'sum'
        }).sort_values('revenue', ascending=False)
        cashier_data['share'] = (cashier_data['revenue'] / total_revenue * 100).round(2)
        st.dataframe(cashier_data, use_container_width=True)
        fig = px.bar(cashier_data.reset_index(), x='cashier', y='revenue', title="Выручка по кассирам", color='revenue')
        fig.update_layout(height=400, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)

    elif report_type == "ABC/XYZ анализ":
        st.subheader("📊 ABC/XYZ анализ")
        category_rev = df.groupby('product_category')['revenue'].sum().sort_values(ascending=False)
        total = category_rev.sum()

        abc_labels = []
        cumsum = 0
        for rev in category_rev:
            cumsum += rev
            percent = cumsum / total
            if percent <= 0.8:
                abc_labels.append('A')
            elif percent <= 0.95:
                abc_labels.append('B')
            else:
                abc_labels.append('C')

        xyz_result = {}
        for cat in df['product_category'].unique():
            cat_data = df[df['product_category'] == cat]
            if len(cat_data) > 1:
                coef_var = cat_data['quantity'].std() / (cat_data['quantity'].mean() + 0.001)
            else:
                coef_var = 1
            if coef_var < 0.1:
                xyz_result[cat] = 'X'
            elif coef_var < 0.25:
                xyz_result[cat] = 'Y'
            else:
                xyz_result[cat] = 'Z'

        result = []
        for i, cat in enumerate(category_rev.index):
            result.append({
                'Категория': cat,
                'Выручка': f"{category_rev[cat]:,.0f}",
                'Кол-во': int(df[df['product_category'] == cat]['quantity'].sum()),
                'ABC': abc_labels[i],
                'XYZ': xyz_result.get(cat, 'Z')
            })
        st.dataframe(pd.DataFrame(result), use_container_width=True)

    elif report_type == "По месяцам":
        st.subheader("📅 Продажи по месяцам")
        df['month'] = pd.to_datetime(df['date']).dt.strftime('%B %Y')
        monthly = df.groupby('month')['revenue'].sum().sort_values(ascending=False).round(0)
        st.dataframe(pd.DataFrame({'Месяц': monthly.index, 'Выручка': monthly.values}), use_container_width=True)
        fig = px.line(monthly.reset_index(), x='month', y='revenue', title="Динамика продаж по месяцам")
        fig.update_layout(height=350, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig, use_container_width=True)

    if st.button("🔙 На главную", use_container_width=True):
        st.session_state.page = "home"
        st.rerun()


# ------------------------- ДОБАВЛЕНИЕ ПРОДАЖИ -------------------------
def show_add_sale():
    st.title("➕ Добавить продажу")
    st.markdown("---")

    with st.form("add_sale_form"):
        col1, col2 = st.columns(2)
        with col1:
            date = st.date_input("Дата", datetime.date.today())
            category = st.selectbox("Категория",
                                    ['Торты', 'Пирожные', 'Печенье', 'Капкейки', 'Макаруны', 'Эклеры', 'Выпечка',
                                     'Салаты', 'Первые блюда', 'Гарниры', 'Напитки'])
            product_name = st.text_input("Название блюда")
            quantity = st.number_input("Количество", min_value=1, value=1, step=1)
        with col2:
            price = st.number_input("Цена (руб.)", min_value=1, value=100, step=10)
            payment_type = st.selectbox("Способ оплаты", ['Наличные', 'Безналичные'])
            status = st.selectbox("Статус", ['Завершен', 'Отменен', 'Ожидает', 'Готовится'])
            cashier = st.selectbox("Кассир",
                                   ['Вольк А.С.', 'Иванова М.А.', 'Петрова С.В.', 'Сидорова Е.Н.', 'Козлова О.Д.',
                                    'Морозова А.И.'])
            description = st.selectbox("Описание",
                                       ['Домашняя выпечка', 'Классические блюда', 'Диетическое меню', 'Детское меню',
                                        'Бизнес-ланч', 'Фирменное блюдо', 'Сезонное предложение', 'Новинка'])
            drinks = st.selectbox("Напитки",
                                  ['Чай', 'Кофе', 'Компот из сухофруктов', 'Морс клюквенный', 'Сок апельсиновый',
                                   'Кола', 'Лимонад', 'Какао'])
            breakfast = st.selectbox("Завтрак", ['Круассан с джемом', 'Бутерброд с сыром', 'Овсяная каша', 'Яичница',
                                                 'Блины со сметаной', 'Сырники', 'Гренки', 'Мюсли с йогуртом',
                                                 'Без завтрака'])

        submitted = st.form_submit_button("✅ Сохранить", use_container_width=True)

        if submitted:
            if not product_name:
                st.error("❌ Введите название блюда!")
            else:
                data = (date.strftime('%Y-%m-%d'), category, product_name, quantity, price, payment_type, status,
                        cashier, description, drinks, breakfast)
                if add_sale(data):
                    st.success("✅ Продажа успешно добавлена!")
                    st.rerun()
                else:
                    st.error("❌ Ошибка при добавлении!")

    if st.button("🔙 На главную", use_container_width=True):
        st.session_state.page = "home"
        st.rerun()


# ------------------------- СТРАНИЦА СКАЧИВАНИЯ -------------------------
def show_downloads():
    st.title("💿 Скачать приложения")
    st.markdown("---")

    with st.expander("💻 Десктопное приложение", expanded=True):
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("**Кондитерская v3.0** для Windows")
            st.markdown("✅ Учёт продаж | ✅ Отчёты | ✅ Без установки Python")
        with col2:
            exe_path = 'static/downloads/Кондитерская_Desktop.exe'
            if os.path.exists(exe_path):
                with open(exe_path, 'rb') as f:
                    st.download_button(
                        label="⬇️ Скачать EXE",
                        data=f,
                        file_name="Кондитерская_Desktop.exe",
                        mime="application/octet-stream",
                        use_container_width=True
                    )
                st.caption("📦 ~35 МБ")
            else:
                st.warning("⚠️ Файл не найден")

    st.markdown("---")

    with st.expander("📱 Мобильное приложение", expanded=True):
        col1, col2 = st.columns([2, 1])
        with col1:
            st.markdown("**Кондитерская Mobile** для Android")
            st.markdown("✅ Учёт продаж | ✅ Добавление | ✅ На телефоне")
        with col2:
            apk_paths = ['static/downloads/app-debug.apk', 'static/downloads/Кондитерская.apk']
            found_path = None
            for path in apk_paths:
                if os.path.exists(path):
                    found_path = path
                    break

            if found_path:
                file_name = os.path.basename(found_path)
                with open(found_path, 'rb') as f:
                    st.download_button(
                        label="⬇️ Скачать APK",
                        data=f,
                        file_name=file_name,
                        mime="application/vnd.android.package-archive",
                        use_container_width=True)
                size = os.path.getsize(found_path) / (1024 * 1024)
                st.caption(f"📦 ~{size:.1f} МБ")
            else:
                st.warning("⚠️ APK не найден")

    st.markdown("---")
    if st.button("🔙 На главную", use_container_width=True):
        st.session_state.page = "home"
        st.rerun()


# ------------------------- ЗАПУСК -------------------------
if __name__ == "__main__":
    if "user" not in st.session_state:
        login_page()
    else:
        main_page()
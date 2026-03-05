import streamlit as st
import qrcode
from PIL import Image, ImageDraw
import io

# Настройка страницы
st.set_page_config(page_title="QR-генератор с дизайном", page_icon="📱")

# Заголовок
st.title("📱 Генератор QR-кодов")
st.markdown("Создайте свой уникальный QR-код с логотипом и цветами")

# Боковая панель настроек
with st.sidebar:
    st.header("Настройки QR-кода")
    data = st.text_input("Текст или ссылка", value="https://example.com")
    fill_color = st.color_picker("Цвет QR-кода", value="#000000")
    back_color = st.color_picker("Цвет фона", value="#FFFFFF")
    box_size = st.slider("Размер ячейки (box_size)", min_value=5, max_value=20, value=10)
    border = st.slider("Ширина границы", min_value=1, max_value=10, value=4)
    
    st.header("Логотип (необязательно)")
    logo_file = st.file_uploader("Загрузите изображение", type=["png", "jpg", "jpeg"])
    logo_size = st.slider("Размер логотипа (% от QR-кода)", min_value=10, max_value=40, value=25) / 100

# Генерация QR-кода
if st.button("Сгенерировать QR-код"):
    if data:
        # Создаем QR-код
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,  # Высокий уровень коррекции для логотипа
            box_size=box_size,
            border=border,
        )
        qr.add_data(data)
        qr.make(fit=True)
        
        # Генерируем изображение
        qr_img = qr.make_image(fill_color=fill_color, back_color=back_color).convert('RGB')
        
        # Добавляем логотип, если он загружен
        if logo_file is not None:
            logo = Image.open(logo_file)
            # Рассчитываем размер логотипа (процент от QR-кода)
            qr_width, qr_height = qr_img.size
            logo_max_size = int(min(qr_width, qr_height) * logo_size)
            logo.thumbnail((logo_max_size, logo_max_size), Image.Resampling.LANCZOS)
            
            # Вычисляем позицию для вставки (центр)
            pos_x = (qr_width - logo.width) // 2
            pos_y = (qr_height - logo.height) // 2
            
            # Если логотип имеет прозрачность (RGBA), конвертируем в RGB
            if logo.mode == 'RGBA':
                # Создаем маску для прозрачности
                mask = logo.split()[3]
                qr_img.paste(logo, (pos_x, pos_y), mask)
            else:
                qr_img.paste(logo, (pos_x, pos_y))
        
        # Сохраняем изображение в байтовый поток для скачивания
        buf = io.BytesIO()
        qr_img.save(buf, format="PNG")
        buf.seek(0)
        
        # Отображаем результат
        st.image(qr_img, caption="Ваш QR-код", use_column_width=True)
        
        # Кнопка для скачивания
        st.download_button(
            label="Скачать QR-код (PNG)",
            data=buf,
            file_name="qrcode.png",
            mime="image/png"
        )
    else:
        st.error("Введите текст или ссылку для генерации")
"""PDF To Image
Программа создаёт отдельные изображения страниц pdf файла.

Через консоль задаётся директория pdf файла, с помощью
дополнительных аргументов можно настраивать тип изображения
и DPI (стандартно в формате png, 300 DPI).
"""

import argparse
import os

import pymupdf as fitz

# Форматы изображения.
FORMAT_LIST = [
    "png", "jpeg", "jpg", "pnm", "pgm",
    "ppm", "pbm", "pam", "psd", "ps"
]
# Формат изображения по умолчанию
STANDARD_FORMAT = "png"

# DPI изображения по умолчанию
STANDARD_DPI = 300

# Форматы поддерживающие цветовые модели изображения.
COLORSPACES = {
    "RGB": ["png", "jpeg", "jpg", "pnm", "ppm", "pam", "psd", "ps"],
    "GRAY": ["png", "jpeg", "jpg", "pnm", "pgm", "pam", "psd", "ps"],
    "CMYK": ["jpeg", "jpg", "psd", "ps"]
}
# Цветовая модель изображения по умолчанию
STANDARD_COLORSPACE = "RGB"

# Прозрачность по умолчанию
ALPHA = False
# Форматы поддерживающие прозрачность.
ALPHA_LIST = ["png", "pam", "psd", "ps"]


def pdf_to_image(
        path=None, format=STANDARD_FORMAT, dpi=STANDARD_DPI,
        colorspace=STANDARD_COLORSPACE, alpha=ALPHA,
        image_folder=None, no_folder=False
):
    """Функция конвертации pdf в изображение.

    Функция разбивает pdf файл на страницы и преобразует каждую в отдельное
    изображение (png, jpeg, jpg, pnm, pgm, ppm, pbm, pam, psd, ps).

    Args:
        path (str): Путь к pdf файлу
        format (str): Формат изображения (стандартно: png,
            доступны: jpeg, jpg, pnm, pgm, ppm, pbm, pam, psd, ps)
        dpi (int | str): DPI (стандартно: 300)
        colorspace (str): Цветовая модель (стандартно: RGB,
            доступны: GRAY, CMYK)

    Returns:
        str: Сообщение о результате работы программы

    Raises:
        ValueError: Ошибка вызывается при несоотвествии типов входных данных
        и аргументов функции
    """
    # Получение файла для конвертации
    path = os.path.abspath(path)
    try:
        pdf_file = fitz.open(path)
    except Exception:
        return "Файл не найден."

    # Проверка формата изображения
    try:
        if not format or format.lower() not in FORMAT_LIST:
            raise ValueError
        format = format.lower()
        if alpha and format not in ALPHA_LIST:
            raise TypeError
    except ValueError:
        return (
            f"Неверное значение формата: {format}. "
            "Аргумент format должен быть одним из форматов: "
            f"{', '.join(FORMAT_LIST)}."
        )
    except TypeError:
        return (
            f"Формат изображения {format} не поддерживает прозрачность."
            f"Форматы, поддерживающие прозрачность: "
            f"{', '.join(ALPHA_LIST)}."
        )
    except Exception as e:
        print(e)
        return f"Ошибка конвертации (формат изображения). {e}"

    # Проверка DPI изображения
    try:
        if not dpi:
            raise ValueError
        dpi = int(dpi)
        if dpi <= 0:
            raise ValueError
    except ValueError:
        return (
            f"Неверное значение DPI: {dpi}. Параметр dpi должен быть "
            "целым положительным числом."
        )
    except Exception as e:
        return (f"Ошибка конвертации (dpi). {e}")

    # Проверка значения цветовой модели изображения
    try:
        if not colorspace or colorspace.upper() not in COLORSPACES.keys():
            raise ValueError
        colorspace = colorspace.upper()
        if format not in COLORSPACES[colorspace.upper()]:
            raise TypeError
    except ValueError:
        return (
            f"Неверное значение цветовой модели: {colorspace}. "
            "Аргумент colorspace должен быть одним из форматов: "
            f"{', '.join(COLORSPACES.keys())}."
        )
    except TypeError:
        return (
            f"Формат изображения {format} не поддерживает цветовую модель "
            f"{colorspace}. Форматы, поддерживающие {colorspace}: "
            f"{', '.join(COLORSPACES[colorspace.upper()])}."
        )
    except Exception as e:
        return (f"Ошибка конвертации (цветовая модель). {e}")

    # Создание директории для изображений.
    file_folder = os.path.split(path)[0]  # Директория файла.
    file_basename = os.path.basename(path)  # Название файла с расширением.
    file_name = os.path.splitext(file_basename)[0]  # Название файла.
    page_amount = pdf_file.page_count  # Количество страниц.
    if not image_folder:
        if no_folder:
            image_folder = file_folder
        else:
            image_folder = os.path.join(file_folder, file_name)
    if not os.path.exists(image_folder):
        os.makedirs(image_folder)

    # Конвертация.
    for page_number, page in enumerate(pdf_file):
        pix = page.get_pixmap(dpi=dpi, colorspace=colorspace, alpha=alpha)
        pix.save(f"{image_folder}/{file_name}_{page_number}.{format}")
    pdf_file.close()

    return (
        f"Название файла: {file_basename}\n"
        f"Директория файла: {file_folder}\n"
        f"Количество страниц: {page_amount}\n"
        f"Формат: {format}\n"
        f"DPI: {dpi}\n"
        f"Цветовая модель: {colorspace}\n"
        f"Прозрачность: {'Да' if alpha else 'Нет'}\n"
        f"Директория изображений: {image_folder}"
    )


def get_args():
    """Функция получения аргументов, введённых через консоль."""
    parser = argparse.ArgumentParser(
        prog="PDF To Image Script",
        description=(
            "Программа создаёт отдельные изображения "
            "каждой страницы pdf файла"
        ),
        epilog="(c) Andrey Karakhtanov",
    )
    parser.add_argument("-p", "--path", help="Путь к pdf файлу")
    parser.add_argument(
        "-f", "--format", nargs="?", default=STANDARD_FORMAT,
        help="Формат конечного изображения",
    )
    parser.add_argument(
        "-d", "--dpi", nargs="?", default=STANDARD_DPI,
        help="DPI конечного изображения"
    )
    parser.add_argument(
        "-c", "--colorspace", nargs="?", default=STANDARD_COLORSPACE,
        help="цветовая модель конечного изображения"
    )
    parser.add_argument(
        "-a", "--alpha", action="store_true",
        help="Прозрачность конечного изображения"
    )
    parser.add_argument(
        "-i", "--image_folder", nargs="?",
        help="Путь до директории изображений"
    )
    parser.add_argument(
        "-nf", "--no_folder", action="store_true", help="Не создавать папку"
    )
    args = parser.parse_args()
    return vars(args)


def main():
    """Запуск программы."""
    pdf_args = get_args()
    if not pdf_args["path"]:
        all_items = os.listdir()
        pdf_files = [item for item in all_items if item.endswith(".pdf")]
        if pdf_files:
            for path in pdf_files:
                pdf_args["path"] = path
                message = pdf_to_image(**pdf_args)
                print(message)
                if path != pdf_files[-1]:
                    print("---")
        else:
            print("Файлы с расширением .pdf не найдены.")
    else:
        message = pdf_to_image(**pdf_args)
        print(message)


if __name__ == "__main__":
    main()

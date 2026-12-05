
from pathlib import Path
from uuid import uuid4


class InvalidFileError(Exception):
    """Файл имеет неподдерживаемый формат или неверную сигнатуру."""
    pass


class FileTooLargeError(Exception):
    """Размер файла превышает установленный лимит."""
    pass


class StorageError(Exception):
    """Ошибка при чтении, записи или удалении файла."""
    pass



# максимальный размер изображения: 15 MiB
IMAGE_MAX_SIZE = 15 * 1024 * 1024

# максимальный размер видео: 150 MiB
VIDEO_MAX_SIZE = 150 * 1024 * 1024

# размер одной порции при чтении: 1 MiB
CHUNK_SIZE = 1024 * 1024


ALLOWED_FORMATS = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".mp4": "video/mp4",
    ".webm": "video/webm"
}


# куда сохранение
UPLOAD_DIR = Path(__file__).resolve().parent.parent / "uploads"



def detect_file_type(header: bytes) -> str | None:
    """
    Определяет MIME-тип файла по его начальным байтам.
    Возвращает MIME-тип или None, если формат неизвестен.
    """


    if header.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"


    elif header.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"


    elif (
        len(header) >= 12
        and header.startswith(b"RIFF")
        and header[8:12] == b"WEBP"
    ):
        return "image/webp"


    elif len(header) >= 8 and header[4:8] == b"ftyp":
        return "video/mp4"


    elif header.startswith(b"\x1a\x45\xdf\xa3"):
        return "video/webm"

    return None




def _read_chunk(file_obj, size: int = CHUNK_SIZE) -> bytes:
    """
    Читает одну порцию файла.
    Не загружает весь файл в оперативную память.
    """

    try:
        chunk = file_obj.read(size)

    except Exception as exc:
        raise StorageError("Ошибка чтения загружаемого файла.") from exc

    if not isinstance(chunk, bytes):
        raise StorageError("Файловый поток должен возвращать bytes.")

    return chunk


def _read_first_chunk(file_obj) -> bytes:
    """
    Считывает начальную порцию размером до CHUNK_SIZE.
    Собирает её полностью, даже если поток возвращает
    данные небольшими частями.
    """

    data = bytearray()

    while len(data) < CHUNK_SIZE:
        chunk = _read_chunk(file_obj, CHUNK_SIZE - len(data))

        if not chunk:
            break

        data.extend(chunk)

    return bytes(data)



def _remove_partial_file(file_path: Path) -> None:
    """
    Удаляет файл, который не удалось сохранить полностью.
    """

    try:
        file_path.unlink(missing_ok=True)

    except OSError as exc:
        raise StorageError(
            "Не удалось удалить недописанный файл."
        ) from exc




def save_upload(file_obj, original_name: str) -> dict:
    """
    Проверяет и сохраняет загруженный файл.

    file_obj:
        Файловый поток, например UploadFile.file.

    original_name:
        Исходное имя загруженного файла.

    Возвращает словарь:
        stored_name
        mime_type
        size_bytes
    """

    

    if not isinstance(original_name, str) or not original_name.strip():
        raise InvalidFileError("Не указано имя файла.")

    
    extension = Path(original_name).suffix.lower()

    
    if extension not in ALLOWED_FORMATS:
        raise InvalidFileError("Неподдерживаемое расширение файла.")

    
    expected_mime = ALLOWED_FORMATS[extension]

    

    if expected_mime.startswith("image/"):
        max_size = IMAGE_MAX_SIZE
    else:
        max_size = VIDEO_MAX_SIZE

    

    first_chunk = _read_first_chunk(file_obj)

    
    if not first_chunk:
        raise InvalidFileError("Загружен пустой файл.")

    actual_mime = detect_file_type(first_chunk)


    if actual_mime != expected_mime:
        raise InvalidFileError(
            "Содержимое файла не соответствует его расширению."
        )

    size_bytes = len(first_chunk)

    if size_bytes > max_size:
        raise FileTooLargeError(
            "Файл превышает допустимый размер."
        )



    # UUID используется вместо исходного имени пользователя
    stored_name = f"{uuid4().hex}{extension}"

    # полный путь к новому файлу
    file_path = UPLOAD_DIR / stored_name

    # показывает, создала ли функция файл
    file_created = False

    

    try:

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


        with file_path.open("xb") as destination:

            file_created = True

            destination.write(first_chunk)


            while True:

                chunk = _read_chunk(file_obj)


                if not chunk:
                    break


                new_size = size_bytes + len(chunk)


                if new_size > max_size:
                    raise FileTooLargeError(
                        "Файл превышает допустимый размер."
                    )


                destination.write(chunk)

                size_bytes = new_size

   

    except (InvalidFileError, FileTooLargeError, StorageError):


        if file_created:
            _remove_partial_file(file_path)


        raise

    except OSError as exc:


        if file_created:
            _remove_partial_file(file_path)

        raise StorageError(
            "Ошибка при сохранении файла на диск."
        ) from exc

    except Exception as exc:


        if file_created:
            _remove_partial_file(file_path)

        raise StorageError(
            "Непредвиденная ошибка при сохранении файла."
        ) from exc


    return {
        "stored_name": stored_name,
        "mime_type": expected_mime,
        "size_bytes": size_bytes
    }

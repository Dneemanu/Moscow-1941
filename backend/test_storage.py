import io
from types import SimpleNamespace
from unittest.mock import patch

import app.storage as storage



def test_valid_formats():

    test_files = [
        (
            "hero.jpg",
            b"\xff\xd8\xff" + b"\x00" * 20,
            "image/jpeg"
        ),
        (
            "hero.jpeg",
            b"\xff\xd8\xff" + b"\x00" * 20,
            "image/jpeg"
        ),
        (
            "hero.png",
            b"\x89PNG\r\n\x1a\n" + b"\x00" * 20,
            "image/png"
        ),
        (
            "hero.webp",
            b"RIFF" + b"\x00" * 4 + b"WEBP" + b"\x00" * 20,
            "image/webp"
        ),
        (
            "battle.mp4",
            b"\x00\x00\x00\x18ftypisom" + b"\x00" * 20,
            "video/mp4"
        ),
        (
            "battle.webm",
            b"\x1a\x45\xdf\xa3" + b"\x00" * 20,
            "video/webm"
        )
    ]

    for filename, content, expected_mime in test_files:

        result = storage.save_upload(
            io.BytesIO(content),
            filename
        )

        assert result["mime_type"] == expected_mime
        assert result["size_bytes"] == len(content)

        assert set(result.keys()) == {
            "stored_name",
            "mime_type",
            "size_bytes"
        }

        saved_path = storage.UPLOAD_DIR / result["stored_name"]

        assert saved_path.exists()
        assert saved_path.read_bytes() == content

        saved_path.unlink()

        print(f"[OK] {filename} успешно обработан")




def expect_error(expected_error, function):

    try:
        function()

    except expected_error:
        print(f"[OK] Получено исключение: {expected_error.__name__}")

    except Exception as exc:
        raise AssertionError(
            f"Получена неправильная ошибка: {type(exc).__name__}"
        ) from exc

    else:
        raise AssertionError(
            f"Ожидалось исключение {expected_error.__name__}"
        )




def test_invalid_files():



    expect_error(
        storage.InvalidFileError,
        lambda: storage.save_upload(
            io.BytesIO(b"some data"),
            "document.txt"
        )
    )



    expect_error(
        storage.InvalidFileError,
        lambda: storage.save_upload(
            io.BytesIO(b"\x89PNG\r\n\x1a\n" + b"\x00" * 20),
            "fake.jpg"
        )
    )


    expect_error(
        storage.InvalidFileError,
        lambda: storage.save_upload(
            io.BytesIO(b""),
            "empty.jpg"
        )
    )



def test_file_size_limits():

   

    image_name = "test-too-large-image"
    image_path = storage.UPLOAD_DIR / f"{image_name}.jpg"

    with (
        patch.object(storage, "CHUNK_SIZE", 8),
        patch.object(storage, "IMAGE_MAX_SIZE", 10),
        patch.object(
            storage,
            "uuid4",
            return_value=SimpleNamespace(hex=image_name)
        )
    ):

        content = b"\xff\xd8\xff" + b"\x00" * 8

        expect_error(
            storage.FileTooLargeError,
            lambda: storage.save_upload(
                io.BytesIO(content),
                "large.jpg"
            )
        )

        assert not image_path.exists()

        print("[OK] Частичный файл изображения удалён")



    video_name = "test-too-large-video"
    video_path = storage.UPLOAD_DIR / f"{video_name}.mp4"

    with (
        patch.object(storage, "CHUNK_SIZE", 8),
        patch.object(storage, "VIDEO_MAX_SIZE", 10),
        patch.object(
            storage,
            "uuid4",
            return_value=SimpleNamespace(hex=video_name)
        )
    ):

        content = b"\x00\x00\x00\x18ftypisom"

        expect_error(
            storage.FileTooLargeError,
            lambda: storage.save_upload(
                io.BytesIO(content),
                "large.mp4"
            )
        )

        assert not video_path.exists()

        print("[OK] Частичный файл видео удалён")



if __name__ == "__main__":

    print("\n=== ПРОВЕРКА РАЗРЕШЁННЫХ ФОРМАТОВ ===")
    test_valid_formats()

    print("\n=== ПРОВЕРКА НЕПРАВИЛЬНЫХ ФАЙЛОВ ===")
    test_invalid_files()

    print("\n=== ПРОВЕРКА ОГРАНИЧЕНИЯ РАЗМЕРА ===")
    test_file_size_limits()

    print("\n=== ВСЕ ТЕСТЫ ПРОЙДЕНЫ ===")

import pytest
# Изменили импорт на новое имя файла
from main import get_filtered_data


@pytest.fixture
def create_csv_files(tmp_path):
    """Фикстура для создания временных CSV файлов перед каждым тестом."""

    def _create_file(filename, content):
        file_path = tmp_path / filename
        file_path.write_text(content, encoding="utf-8")
        return str(file_path)

    return _create_file


def test_successful_filtering_and_sorting(create_csv_files):
    """Проверяет успешную фильтрацию (CTR > 15, Retention < 40) и сортировку по убыванию CTR."""
    csv_content1 = (
        "title,ctr,retention_rate\n"
        "Я бросил IT и стал фермером,18.2,35\n"
        "Why seniors dont wear ties,9.5,82\n"
    )
    csv_content2 = (
        "title,ctr,retention_rate\n"
        "Как я спал по 4 часа и ничего не понял,22.5,28\n"
        "Clickbait high retention,25.0,50\n"
    )

    file1 = create_csv_files("file1.csv", csv_content1)
    file2 = create_csv_files("file2.csv", csv_content2)

    result = get_filtered_data([file1, file2])

    assert len(result) == 2
    assert result[0]["title"] == "Как я спал по 4 часа и ничего не понял"
    assert result[0]["ctr"] == 22.5
    assert result[1]["title"] == "Я бросил IT и стал фермером"


def test_empty_result_if_no_matches(create_csv_files):
    """Проверяет, что вернется пустой список, если ни одна строка не подходит."""
    csv_content = (
        "title,ctr,retention_rate\n"
        "Обычное видео,5.0,20\n"
        "Слишком длинное видео,16.0,45\n"
    )
    file_path = create_csv_files("test.csv", csv_content)

    result = get_filtered_data([file_path])
    assert result == []


def test_missing_required_headers(create_csv_files):
    """Проверяет, что файл игнорируется, если в нем нет обязательных заголовков."""
    csv_content = (
        "title,bad_column,retention_rate\n"
        "Какое-то видео,20.0,30\n"
    )
    file_path = create_csv_files("bad_headers.csv", csv_content)

    result = get_filtered_data([file_path])
    assert result == []


def test_invalid_data_types_handling(create_csv_files):
    """Проверяет устойчивость к некорректным данным (например, текст вместо чисел)."""
    csv_content = (
        "title,ctr,retention_rate\n"
        "Сломанный CTR,сломано,25\n"
        "Сломанный Retention,20.0,не число\n"
    )
    file_path = create_csv_files("broken_data.csv", csv_content)

    result = get_filtered_data([file_path])
    assert result == []


def test_file_not_found():
    """Проверяет, что отсутствие файла на диске не ломает выполнение скрипта."""
    result = get_filtered_data(["non_existent_file.csv"])
    assert result == []

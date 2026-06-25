main.py основной файл
test_main.py файл с тестами

Для запуска основного файла 
python3 main.py --files stats1.csv stats2.csv --report clickbait

Для тестов
pip3 install pytest
python3 -m pytest test_main.py -v

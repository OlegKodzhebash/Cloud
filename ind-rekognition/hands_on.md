# Hands-on: проверка фото с помощью Amazon Rekognition

**Время:** 30-40 минут. **Стоимость:** меньше 0,01 USD. **Регион:** eu-central-1.

## Цель

Научиться вызывать Amazon Rekognition из Lambda под IAM-ролью, получить теги и результат модерации для фото из S3, а также проверить три сбоя: неверный файл, нехватку прав и большой файл.

## Что нужно перед началом

- Аккаунт AWS и доступ к консоли, включённый бюджет ZeroSpend (ЛР2).
- Регион eu-central-1 выбран в правом верхнем углу консоли.
- На компьютере: фото `photo1.jpg` (любое обычное), фото `photo2.jpg` (другое) и текстовый файл `fake.jpg` (создать, написать «hello»).
- Все ресурсы называть с префиксом `ind-` и добавлять тег `Lab=individual`.

## Шаги

1. **Бакет.** S3, Create bucket. Имя `ind-photos-<уникальный суффикс>`, регион eu-central-1, остальное по умолчанию. В Tags добавить `Lab=individual`. Открыть бакет, Upload, Add files: `photo1.jpg`, `photo2.jpg`, `fake.jpg`.
2. **Роль.** IAM, Roles, Create role. Trusted entity: AWS service, use case: Lambda. Подключить политику `AWSLambdaBasicExecutionRole`. Имя `ind-photo-check-role`, тег `Lab=individual`.
3. **Права.** Открыть роль, Permissions, Add permissions, Create inline policy, вкладка JSON. Вставить содержимое `iam_policy.json` (в одну строку), заменив имя бакета на своё. Имя политики `ind-photo-check-policy`, Create policy.
4. **Функция.** Lambda, Create function, Author from scratch. Имя `ind-photo-check`, Runtime Python, Use an existing role: `ind-photo-check-role`, тег `Lab=individual`. В редакторе заменить `lambda_function.py` на код из одноимённого файла и нажать Deploy. В Configuration, General configuration, Edit поставить Timeout 15 sec.
5. **Основной сценарий.** Вкладка Test, Create new event, имя `photo1`, JSON из `test_events.json`, Save, Test. Ожидается `verdict: approved` и список тегов с уверенностью.
6. **Проверка 1: неверные данные.** Событие `fake` с ключом `fake.jpg`. Ожидается `InvalidImageFormatException`.
7. **Проверка 2: нехватка прав.** В политике роли удалить блок `RekognitionDetectLabels`, сохранить, подождать 10-20 секунд, запустить `photo1`. Ожидается `AccessDeniedException` с упоминанием `rekognition:DetectLabels`. Вернуть блок в политику и убедиться, что `photo1` снова даёт `approved`.
8. **Проверка 3: большой файл.** В CloudShell (eu-central-1) выполнить команды по одной, затем создать событие `big` с ключом `big.jpg`. По документации ожидается ошибка из-за размера; в моём запуске файл был принят (см. отчёт).

```
aws s3 cp s3://ИМЯ_БАКЕТА/photo1.jpg photo1.jpg
head -c 16M /dev/zero > pad.bin
cat photo1.jpg pad.bin > big.jpg
ls -lh big.jpg
aws s3 cp big.jpg s3://ИМЯ_БАКЕТА/big.jpg
```

## Проверка результата

- `photo1`: `verdict: approved`, в `tags` есть хотя бы одна метка, `moderation_flags` пуст.
- `fake`: `verdict: error`, `error_code: InvalidImageFormatException`.
- Без права `DetectLabels`: `error_code: AccessDeniedException`; после возврата права снова `approved`.
- `big`: зафиксировать реальный результат и объяснить его, сверившись с Guidelines and quotas.
- В CloudWatch Logs, группа `/aws/lambda/ind-photo-check`, видны записи START, END и REPORT для каждого запуска.

## Удаление ресурсов

1. Lambda: Actions, Delete function (`ind-photo-check`).
2. CloudWatch, Log groups: удалить `/aws/lambda/ind-photo-check`.
3. IAM, Roles: удалить `ind-photo-check-role` (встроенная политика удалится вместе с ней).
4. S3: Empty бакет, затем Delete.
5. CloudShell: `rm pad.bin photo1.jpg big.jpg`.
6. Проверка: Resource Groups & Tag Editor, eu-central-1, тег `Lab=individual`: список должен быть пустым.

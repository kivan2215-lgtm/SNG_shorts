# SNG Comedy 028 · Лосось в томографе

## Хронология и источники

Весной 2005 года, в субботу в 6:30 утра, Крейг Беннетт купил в местном супермаркете целого мёртвого атлантического лосося. Примерно через час исследователи поместили завёрнутую в пластик рыбу в головную катушку томографа. Постер представили в июне 2009 года на конференции Human Brain Mapping в Сан-Франциско. [Рассказ Беннетта](https://prefrontal.org/blog/2009/09/the-story-behind-the-atlantic-salmon/) · [Постер](https://prefrontal.org/files/posters/Bennett-Salmon-2009.pdf) · [Конференционные тезисы в NeuroImage](https://doi.org/10.1016/S1053-8119%2809%2971202-9)

Полная статья вышла в 2010 году. Craig M. Bennett, Abigail A. Baird, Michael B. Miller, George L. Wolford, «Neural Correlates of Interspecies Perspective Taking in the Post-Mortem Atlantic Salmon: An Argument For Proper Multiple Comparisons Correction», *Journal of Serendipitous and Unexpected Results*, том 1, с. 1–5. Слово *Proper* присутствует в названии полной статьи. DOI конференционных тезисов относится к 2009 году. [Полный текст у автора](https://prefrontal.org/files/papers/Bennett-Salmon-2010.pdf) · [Библиографическая проверка, источник 3](https://tidsskriftet.no/en/2023/09/medicine-and-numbers/statistics-lessons-salmon)

Рыбе предъявили серию фотографий людей в социальных ситуациях и попросили определить эмоцию изображённого человека. Постер указывает 15 снимков и 5,5 минуты. В полной статье на с. 2–3 указаны 48 снимков, двенадцать блоков по четыре, и 5,8 минуты. Для обеих озвучек подходит формулировка «серия снимков». Авторы сообщают о сканере GE Signa 1,5 Тл, экране и зеркале над головной катушкой. [Постер](https://prefrontal.org/files/posters/Bennett-Salmon-2009.pdf) · [Полная статья](https://prefrontal.org/files/papers/Bennett-Salmon-2010.pdf)

В секции *GLM Results* постера из 8 064 проверенных вокселей 16 прошли первоначальный порог. Это общее число по всему выбранному объёму. Авторы описывают кластер в полости черепа объёмом 81 мм³, а в статье упоминают меньшую область в дорсальной части позвоночного столба. По тем же измерениям после поправки на множественные сравнения осталось ноль значимых вокселей. Авторы отдельно применили методы FDR и FWER. [Постер с числами](https://prefrontal.org/files/posters/Bennett-Salmon-2009.pdf) · [Анатомические области в статье, раздел Results](https://prefrontal.org/files/papers/Bennett-Salmon-2010.pdf)

В 2012 году все четверо авторов получили Шнобелевскую премию по нейронаукам. [Репортаж Scientific American, сентябрь 2012](https://www.scientificamerican.com/blog/scicurious-brain/ignobel-prize-in-neuroscience-the-dead-salmon-study/) · [Премии организаторов, раздел 2012](https://improbable.com/ig/winners/#ig2012)

## Реальные данные именно этого лосося

В июле 2009 года Беннетт выложил исходные числовые Т1-измерения и предложил строить из них собственные изображения и объёмные реконструкции. Авторская графика anatomy.py построена непосредственно из этих измерений. Постер, журнальная иллюстрация, готовая анимация и цветная карта активности в эти кадры не включались. Явная свободная лицензия на сами PDF не обнаружена. Для ссылок на первоисточник используются библиографические данные. [Объяснение автора](https://prefrontal.org/blog/2009/07/atlantic-salmon-mri-data/) · [Исходный том](https://prefrontal.org/files/data/SalmonMRI.zip)

Формат ANALYZE 7.5, файлы hires.hdr и hires.img, little-endian int16. Размер сетки 256 × 256 × 124. Физический шаг 0,9375 × 0,9375 × 1,2 мм. Контрольная сумма SHA-256 архива 760347813ccf087791f9f68e6fd1447cb54c38eeff23103a70942466a0fa30af. Контрольная сумма hires.img 1cae2b487107b734309612e626077a8e1b831897f33c08a0e4ff11a6a5034249.

Программа build_anatomy.py скачивает исходные измерения, проверяет их хеш и записывает PNG в anatomy_slices/. Параметр --zip позволяет прочитать локальный архив. Все PNG используют одно фиксированное окно интенсивности. Продольные срезы соответствуют индексам 48–54 исходной оси z при счёте с нуля. В варианте с тремя поперечными сечениями линии на продольном снимке указывают соответствующую координату в исходном объёме. При показе учтены физические размеры воксела. Плоскости сменяются по пространственной координате одного тома. Яркость показывает анатомические ткани.

## Контекстный архив для монтажа

| Файл и размеры | Содержание и кредиты | Условия использования |
|---|---|---|
| 01_species_plate.jpg, 2472 × 807 | Иллюстрация вида Salmo salar, Timothy Knepp, US Fish & Wildlife Service, 2003. | Произведение федерального служащего США, public domain. [Карточка](https://commons.wikimedia.org/wiki/File:Salmo_salar.jpg) |
| 02_fish_counter.jpg, 4524 × 3062 | Торговец с норвежским атлантическим лососем, магазин ICA, Люсечиль, Швеция, 2018. W.carter. | [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) · [Карточка](https://commons.wikimedia.org/wiki/File:Fishmonger_in_ICA_Fish_stall_holding_a_salmon.jpg) |
| 03_atlantic_salmon_noaa.jpg, 800 × 331 | Рисунок вида, NOAA Great Lakes Environmental Research Laboratory. | Public domain US. При использовании указать NOAA/GLERL. [Карточка](https://commons.wikimedia.org/wiki/File:Salmo_salar_GLERL_1.jpg) |
| 04_nimh_research.jpg, 450 × 217 | Исследователь у мониторов с нейровизуализацией, National Institute of Mental Health. | Public domain US. Небольшая контекстная вставка. [Карточка](https://commons.wikimedia.org/wiki/File:Researcher-test.jpg) |
| 05_mri_nih_researchers.jpg, 640 × 507 | Учёные смотрят сквозь тоннель МРТ. Университет штата Огайо, исследование остеоартроза, 2009. NIH / NIAMS. | Public domain US и PDM в карточке. [Карточка](https://commons.wikimedia.org/wiki/File:2009_niams_oai_hi.jpg) |
| 06_empty_mri_ccby.jpg, 2254 × 2056 | Пустой томограф Philips в университетской больнице Сальгренска, Гётеборг, 2008. Jan Ainali. | При использовании указать автора, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) и внесённые изменения. [Карточка](https://commons.wikimedia.org/wiki/File:MRI-Philips.JPG) |
| 07_mri_nist.jpg, 1024 × 856 | Томограф с тестовым объектом, 24 августа 2004 года. S. Russek/NIST. | Public domain US. [Карточка](https://commons.wikimedia.org/wiki/File:MRI-tomograph.jpg) |
| 08_fmri_berkeley.jpg, 2048 × 1536 | Исследовательский fMRI Varian 4T в Helen Wills Neuroscience Institute, Беркли. Загружен в июле 2005 года. | Автор Semiconscious передал работу в public domain. [Карточка](https://commons.wikimedia.org/wiki/File:Varian4T.jpg) |

## Проверка новизны

В сценариях, субтитрах и производственных записях репозитория на опубликованной ревизии 603c6b3717791006c56cb7f584d51c210571e6ac сюжет о томографии мёртвого лосося не обнаружен. Ключ для реестра — dead-atlantic-salmon-fmri-2005.

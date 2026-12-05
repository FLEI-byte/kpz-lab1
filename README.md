# Звіт до лабораторної роботи 1. Контейнеризація

| | |
|---|---|
| Студент (ПІБ) | Кучеренко Влада Вадимівна |
| Група | ІПЗ-3.01 |
| GitHub | FLEI-byte |
| Дата | 23.11.2026 |

## Варіант

```
LOGIN=flei-byte
STACK=python
DEPENDENCY=flask
SINGLE_BASE=python:3.12
FINAL_BASE=python:3.12-alpine
APP_PORT=5350
ENV_NAME=KPZ_ECHO
TOKEN=82d7b3b2
CHANGE_FIELD=cobalt
MEM_LIMIT_MB=128
```

## Середовище

| | |
|---|---|
| ОС хоста | Windows 11 |
| Docker (Engine / Desktop), версія | Docker Desktop 4.95.0, Engine 29.8.2, бекенд WSL 2 |
| Командний рядок (bash / PowerShell) | PowerShell (variant.sh у Git Bash) |

---

## Завдання 0. Перевірка середовища

```
Client:
 Version:           29.8.2
 API version:       1.56
 Go version:        go1.26.8
 Git commit:        7fc2dff
 Built:             Wed Sep 30 19:35:42 2026
 OS/Arch:           windows/amd64
 Context:           desktop-linux

Server: Docker Desktop 4.95.0 (242831)
 Engine:
  Version:          29.8.2
  API version:      1.56 (minimum version 1.40)
  Go version:       go1.26.8
  Git commit:       8af9fe3
  Built:            Wed Sep 30 19:32:25 2026
  OS/Arch:          linux/amd64
  Experimental:     false
 containerd:
  Version:          v2.3.6
  GitCommit:        ee2735368117d2eb259779949d5e75cdafec9761
 runc:
  Version:          1.5.1
  GitCommit:        v1.5.1-0-g8f2685a4
 docker-init:
  Version:          0.19.0
  GitCommit:        de40ad0
```

| | OS/Arch |
|---|---|
| Client | windows/amd64 |
| Server | linux/amd64 |

**Client і Server мають саме такі значення OS/Arch**

>Client і Server мають саме такі значення OS/Arch, адже Client має OS/Arch windows/amd64, тому що це програма docker, яку я запускаю в PowerShell безпосередньо у Windows. Server має linux/amd64, тому що Docker Engine працює не в самій Windows, а в Linux-середовищі WSL 2 (дистрибутив docker-desktop), бо Linux-контейнерам потрібне ядро Linux. Клієнт передає команди серверу через Docker API. Архітектура amd64 однакова, оскільки обидві частини працюють на одному процесорі без емуляції іншої архітектури.


## Завдання 1. Контейнер зсередини і ззовні

```
PS C:\Users\user> docker run -d --name probe alpine:3.20 sleep 3600
Unable to find image 'alpine:3.20' locally
3.20: Pulling from library/alpine
25f1d6b1951a: Pull complete
3a030ca3f633: Download complete
d4050d56ebf2: Download complete
Digest: sha256:d9e853e87e55526f6b2917df91a2115c36dd7c696a35be12163d44e6e2a4b6bc
Status: Downloaded newer image for alpine:3.20
b091b25c4004cdc3b1847502fef177a33f0e5e6dc96946fdc22f3ff9c23bf481
PS C:\Users\user> docker exec probe ps
PID   USER     TIME  COMMAND
    1 root      0:00 sleep 3600
    7 root      0:00 ps
PS C:\Users\user> docker top probe
UID                 PID                 PPID                C                   STIME               TTY                 TIME                CMD
root                587                 562                 0                   17:23               ?                   00:00:00            sleep 3600
PS C:\Users\user> docker inspect -f '{{.State.Pid}}' probe
587
PS C:\Users\user> docker exec probe hostname
b091b25c4004
PS C:\Users\user> docker ps --filter name=probe
CONTAINER ID   IMAGE         COMMAND        CREATED          STATUS          PORTS     NAMES
b091b25c4004   alpine:3.20   "sleep 3600"   25 seconds ago   Up 25 seconds             probe
PS C:\Users\user> docker rm -f probe
probe
```

| Джерело | PID процесу sleep |
|---|---|
| `docker exec probe ps` | 1 |
| `docker top probe` | 587 |
| `docker inspect` | 587 |

**Пояснення різниці номерів.**

> Це той самий процес, але видимий з різних просторів імен PID (PID namespace). Контейнер має власний простір імен, і перший запущений у ньому процес (sleep) отримує номер 1. docker top і docker inspect показують номер того самого процесу з боку хоста Docker, тобто Linux у WSL 2, а не Windows, де він має PID 587.

**Звідки береться ім'я хоста контейнера.**

> Якщо ім'я не задано параметром --hostname, Docker за замовчуванням використовує як hostname скорочений ідентифікатор контейнера (перші 12 символів). Тому результат hostname (b091b25c4004) збігається з CONTAINER ID у docker ps. Ім'я задається в окремому просторі імен UTS.

## Завдання 2. Застосунок і Dockerfile

Посилання на файли: [app/](app/), [Dockerfile](Dockerfile), [.dockerignore](.dockerignore)

```
PS C:\Users\user\kpz\kpz-lab1> curl.exe http://localhost:5350/
{"hostname":"49ca6c36e6c7","token":"82d7b3b2"}
```

```
PS C:\Users\user\kpz\kpz-lab1> docker image ls kpz-app
                                                        i Info →   U  In Use
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
kpz-app:single   d9a56fa34808       1.62GB          417MB    U
```

```
PS C:\Users\user\kpz\kpz-lab1> docker history kpz-app:single
IMAGE          CREATED         CREATED BY                                      SIZE      COMMENT
d9a56fa34808   5 minutes ago   CMD ["python" "app.py"]                         0B        buildkit.dockerfile.v0
<missing>      5 minutes ago   EXPOSE [5350/tcp]                               0B        buildkit.dockerfile.v0
<missing>      5 minutes ago   COPY app/ . # buildkit                          12.3kB    buildkit.dockerfile.v0
<missing>      5 minutes ago   RUN /bin/sh -c pip install --no-cache-dir -r…   15.3MB    buildkit.dockerfile.v0
<missing>      5 minutes ago   COPY app/requirements.txt . # buildkit          12.3kB    buildkit.dockerfile.v0
<missing>      5 minutes ago   WORKDIR /app                                    8.19kB    buildkit.dockerfile.v0
<missing>      10 days ago     CMD ["python3"]                                 0B        buildkit.dockerfile.v0
<missing>      10 days ago     RUN /bin/sh -c set -eux;  for src in idle3 p…   16.4kB    buildkit.dockerfile.v0
<missing>      10 days ago     RUN /bin/sh -c set -eux;   wget -O python.ta…   72.9MB    buildkit.dockerfile.v0
<missing>      10 days ago     ENV PYTHON_SHA256=b5796915dc45ff745cfb4e990a…   0B        buildkit.dockerfile.v0
<missing>      10 days ago     ENV PYTHON_VERSION=3.12.16                      0B        buildkit.dockerfile.v0
<missing>      10 days ago     ENV GPG_KEY=7169605F62C751356D054A26A821E680…   0B        buildkit.dockerfile.v0
<missing>      10 days ago     RUN /bin/sh -c set -eux;  apt-get update;  a…   19.8MB    buildkit.dockerfile.v0
<missing>      10 days ago     ENV LANG=C.UTF-8                                0B        buildkit.dockerfile.v0
<missing>      10 days ago     ENV PATH=/usr/local/bin:/usr/local/sbin:/usr…   0B        buildkit.dockerfile.v0
<missing>      10 days ago     RUN /bin/sh -c set -ex;  apt-get update;  ap…   696MB     buildkit.dockerfile.v0
<missing>      10 days ago     RUN /bin/sh -c set -eux;  apt-get update;  a…   202MB     buildkit.dockerfile.v0
<missing>      10 days ago     RUN /bin/sh -c set -eux;  apt-get update;  a…   65MB      buildkit.dockerfile.v0
<missing>      11 days ago     # debian.sh --arch 'amd64' out/ 'trixie' '@1…   134MB     debuerreotype 0.17
PS C:\Users\user\kpz\kpz-lab1> docker rm -f app
app
```

**Найбільший шар: яка інструкція, з чого складається.**

>Найбільший шар (696MB) створений не Dockerfile, а інструкцією RUN базового образу python:3.12. Вона через apt-get install встановлює інструменти збірки (gcc, g++, make, autoconf), заголовні файли та бібліотеки для розробки (libssl-dev, libpq-dev, libffi-dev, zlib1g-dev та інші), а також imagemagick. Моєму Flask-застосунку під час запуску компілятори не потрібні. Серед шарів, створених Dockerfile, найбільший дає RUN pip install (15.3MB): це Flask та його залежності.

## Завдання 3. Кеш збірки

Посилання: [Dockerfile.bad](Dockerfile.bad)

**Прогноз до сценарію 3.3.**

> > З кешу беруться WORKDIR, COPY requirements.txt і RUN pip install, заново виконується COPY app/, бо змінився лише app.py.

**Прогноз до сценарію 3.4.**

> З кешу візьметься WORKDIR, а COPY app/ та RUN pip install виконаються заново, бо зміна app.py робить недійсним кеш COPY app/ і всіх наступних кроків.

| № | Кроки з кешу (CACHED) | Кроки виконано | Загальний час, с |
|---|---|---|---|
| 3.1 | WORKDIR | COPY requirements.txt, RUN pip install, COPY app/ | 11.87 |
| 3.2 | WORKDIR, COPY requirements.txt, RUN pip install, COPY app/ | жодного | 1.74 |
| 3.3 | WORKDIR, COPY requirements.txt, RUN pip install | COPY app/ | 3.28 |
| 3.4 | WORKDIR | COPY app/, RUN pip install | 10.38 |

<details><summary>Вивід збірок</summary>

```
PS C:\Users\user\kpz\kpz-lab1> $t = Measure-Command { cmd /c "docker build --no-cache --progress=plain -t kpz-app:single . 2>&1" | Out-Host }; "Time: $($t.TotalSeconds) s"
...
#6 [2/5] WORKDIR /app
#6 CACHED

#7 [3/5] COPY app/requirements.txt .
#7 DONE 0.1s

#8 [4/5] RUN pip install --no-cache-dir -r requirements.txt
...
#8 6.229 Successfully installed blinker-1.9.0 click-8.5.1 flask-3.1.2 itsdangerous-2.2.0 jinja2-3.1.6 markupsafe-3.0.4 werkzeug-3.1.9
...
#8 DONE 6.7s

#9 [5/5] COPY app/ .
#9 DONE 0.1s
...
Time: 11.8668991 s
```

```
PS C:\Users\user\kpz\kpz-lab1> $t = Measure-Command { cmd /c "docker build --progress=plain -t kpz-app:single . 2>&1" | Out-Host }; "Time: $($t.TotalSeconds) s"
...
#6 [3/5] COPY app/requirements.txt .
#6 CACHED

#7 [4/5] RUN pip install --no-cache-dir -r requirements.txt
#7 CACHED

#8 [2/5] WORKDIR /app
#8 CACHED

#9 [5/5] COPY app/ .
#9 CACHED
...
Time: 1.7389375 s
```

```
PS C:\Users\user\kpz\kpz-lab1> $t = Measure-Command { cmd /c "docker build --progress=plain -t kpz-app:single . 2>&1" | Out-Host }; "Time: $($t.TotalSeconds) s"
...
#6 [3/5] COPY app/requirements.txt .
#6 CACHED

#7 [2/5] WORKDIR /app
#7 CACHED

#8 [4/5] RUN pip install --no-cache-dir -r requirements.txt
#8 CACHED

#9 [5/5] COPY app/ .
#9 DONE 0.1s
...
Time: 3.2806914 s
```

```
PS C:\Users\user\kpz\kpz-lab1> $t = Measure-Command { cmd /c "docker build --progress=plain -f Dockerfile.bad -t kpz-app:bad . 2>&1" | Out-Host }; "Time: $($t.TotalSeconds) s"
...
#6 [2/4] WORKDIR /app
#6 CACHED

#7 [3/4] COPY app/ .
#7 DONE 0.3s

#8 [4/4] RUN pip install --no-cache-dir -r requirements.txt
...
#8 6.194 Successfully installed blinker-1.9.0 click-8.5.1 flask-3.1.2 itsdangerous-2.2.0 jinja2-3.1.6 markupsafe-3.0.4 werkzeug-3.1.9
...
#8 DONE 6.7s
...
Time: 10.3753192 s
```

</details>

**Порівняння прогнозу з результатом. Чим пояснюється різниця 3.3 і 3.4.**

> Обидва прогнози повністю справдилися. У сценарії 3.3 файл requirements.txt копіюється окремо до основного коду і не змінювався, тому Docker використав кеш для встановлення залежностей, оновивши лише шар COPY app/ (збірка зайняла 3.28 с). Натомість у Dockerfile.bad (сценарій 3.4) уся директорія app/ копіюється до кроку RUN pip install. Через це зміна одного рядка в app.py скинула кеш не лише для COPY app/, а й для всіх наступних інструкцій, що змусило заново завантажувати та встановлювати всі залежності (збірка зайняла 10.38 с)

## Завдання 4. Багатоетапна збірка

Посилання: [Dockerfile.multi](Dockerfile.multi)

```
PS C:\Users\user\kpz\kpz-lab1> curl.exe http://localhost:8081/
{"cobalt":false,"hostname":"a21adcef501e","token":"82d7b3b2"}
```

```
PS C:\Users\user\kpz\kpz-lab1> docker image ls kpz-app
                                                        i Info →   U  In Use
IMAGE            ID             DISK USAGE   CONTENT SIZE   EXTRA
kpz-app:bad      671468a6fca6       1.64GB          423MB
kpz-app:multi    7fd9da95514f       98.8MB         23.6MB
kpz-app:single   197d43adc7d2       1.62GB          417MB
```

```
PS C:\Users\user\kpz\kpz-lab1> docker history kpz-app:multi
IMAGE          CREATED          CREATED BY                                      SIZE      COMMENT
7fd9da95514f   36 seconds ago   CMD ["/venv/bin/python" "app.py"]               0B        buildkit.dockerfile.v0
<missing>      36 seconds ago   EXPOSE [5350/tcp]                               0B        buildkit.dockerfile.v0
<missing>      36 seconds ago   COPY app/app.py . # buildkit                    12.3kB    buildkit.dockerfile.v0
<missing>      36 seconds ago   COPY /venv /venv # buildkit                     19.1MB    buildkit.dockerfile.v0
<missing>      48 seconds ago   WORKDIR /app                                    8.19kB    buildkit.dockerfile.v0
<missing>      4 weeks ago      CMD ["python3"]                                 0B        buildkit.dockerfile.v0
<missing>      4 weeks ago      RUN /bin/sh -c set -eux;  for src in idle3 p…   16.4kB    buildkit.dockerfile.v0
<missing>      4 weeks ago      RUN /bin/sh -c set -eux;   apk add --no-cach…   44.1MB    buildkit.dockerfile.v0
<missing>      4 weeks ago      ENV PYTHON_SHA256=b5796915dc45ff745cfb4e990a…   0B        buildkit.dockerfile.v0
<missing>      4 weeks ago      ENV PYTHON_VERSION=3.12.16                      0B        buildkit.dockerfile.v0
<missing>      4 weeks ago      ENV GPG_KEY=7169605F62C751356D054A26A821E680…   0B        buildkit.dockerfile.v0
<missing>      4 weeks ago      RUN /bin/sh -c set -eux;  apk add --no-cache…   2.81MB    buildkit.dockerfile.v0
<missing>      4 weeks ago      ENV LANG=C.UTF-8                                0B        buildkit.dockerfile.v0
<missing>      4 weeks ago      ENV PATH=/usr/local/bin:/usr/local/sbin:/usr…   0B        buildkit.dockerfile.v0
<missing>      4 weeks ago      CMD ["/bin/sh"]                                 0B        buildkit.dockerfile.v0
<missing>      4 weeks ago      ADD alpine-minirootfs-3.24.4-x86_64.tar.gz /…   9.09MB    buildkit.dockerfile.v0
```

| Образ | Базовий образ | Розмір |
|---|---|---|
| single | python:3.12 | 1.62GB (content 417MB) |
| multi | python:3.12-alpine | 98.8MB (content 23.6MB) |

Образ multi приблизно у 16 разів менший за single за DISK USAGE.

**Що є в single і відсутнє в multi (кожен пункт з підтвердженням).**

| № | Що | Як перевірено |
|---|---|---|
| 1 | Компілятор gcc | `docker run --rm kpz-app:single gcc --version` виводить 14.2.0; для multi: `executable file not found in $PATH` |
| 2 | Система контролю версій git | `docker run --rm kpz-app:single git --version` виводить 2.47.3; для multi: `executable file not found in $PATH` |
| 3 | Оболонка bash | `docker run --rm kpz-app:single bash --version` виводить 5.2.37; для multi: `executable file not found in $PATH` |


## Завдання 5. Ліміт пам'яті

Ліміт: 128 МБ

| N, МБ | Код завершення |
|---|---|
| ліміт / 2 = 64 | 0 |
| ліміт × 2 = 256 | 137 |

```
PS C:\Users\user\kpz\kpz-lab1> docker run --name oom --memory=128m --memory-swap=128m python:3.12-slim python -c "b = b'x' * (256*1024*1024)"
...
PS C:\Users\user\kpz\kpz-lab1> docker inspect -f 'OOMKilled={{.State.OOMKilled}} Exit={{.State.ExitCode}}' oom
OOMKilled=true Exit=137
```

Пошук максимального N:

| Спроба | N, МБ | Код завершення |
|---|---|---|
| 1 | 64 | 0 |
| 2 | 256 | 137 |
| 3 | 128 | 137 |
| 4 | 96 | 0 |
| 5 | 112 | 0 |
| 6 | 120 | 0 |
| 7 | 124 | 137 |
| 8 | 122 | 0 |
| 9 | 123 | 0 |

Максимальне N, що завершується з кодом 0: 123 МБ

**Що означає код завершення і як його отримано.**

> Код 137 = 128 + 9: процес примусово завершений сигналом SIGKILL (9). Контейнер перевищив ліміт пам'яті cgroup, і його процес зупинив OOM killer ядра Linux, що підтверджує OOMKilled=true. Код отримано через $LASTEXITCODE після docker run та через docker inspect.

**Чому максимальне N менше за ліміт, на що витрачається різниця.**

> Ліміт 128 МБ поширюється на всю пам'ять контейнера, а не лише на створений об'єкт bytes. Крім нього, пам'ять займають сам інтерпретатор Python, завантажені модулі та бібліотеки, купа і стек процесу, а також службові структури ядра (зокрема таблиці сторінок). Тому для даних лишилося 123 МБ, різниця близько 5 МБ.


## Завдання 6. PID 1 і сигнали

**Прогноз часу зупинки.**

| Конфігурація | Прогноз, с |
|---|---|
| А. exec-форма | 10 |
| Б. через shell | 10 |
| В. з `--init` | 1 |

| Конфігурація | Дерево процесів (`docker top`) | Час зупинки, с | Код завершення |
|---|---|---|---|
| А | `python app.py` (PID 2040, PPID 2015) | 3.41 | 137 |
| Б | `sh -c python app.py` (2127) → `python app.py` (2141) | 3.41 | 137 |
| В | `/sbin/docker-init -- python app.py` (2217) → `python app.py` (2232) | 0.29 | 143 |

**Пояснення результату А.**

> Python є PID 1 у контейнері та не має обробника SIGTERM. Для PID 1 ядро не застосовує типову дію сигналу, тому SIGTERM проігноровано. Після очікування Docker надіслав SIGKILL: код 137 = 128 + 9. Прогнозувалося 10 с, фактично 3.41 с; причину цієї різниці не встановлено.

**Пояснення результату Б.**

> PID 1 тут є sh, а python є його дочірнім процесом. SIGTERM отримав sh, який не передав його python і сам не завершився. Після очікування контейнер примусово зупинено SIGKILL, код 137. Час 3.41 с, а не прогнозовані 10 с.

**Пояснення результату В.**

> PID 1 є docker-init. Він отримав SIGTERM і передав його python. Python тут не PID 1, тому спрацювала типова дія сигналу і процес завершився. Код 143 = 128 + 15, час 0.29 с.
>

## Завдання 7. Публікація в registry

| | |
|---|---|
| Коміт | `4f386c2` |
| Образ | `ghcr.io/flei-byte/kpz-app:4f386c2` |
| Дайджест | `sha256:0523b938fff0e9fc51f7a43cca25a3f58e0d358d6a12caf2ac7c711466899fd1` |
| Посилання на пакет | https://github.com/users/FLEI-byte/packages/container/package/kpz-app |

```
PS C:\Users\user\kpz\kpz-lab1> docker push "${img}:$TAG"
The push refers to repository [ghcr.io/flei-byte/kpz-app]
44136fa355b3: Already exists
881fc932939e: Layer already exists
aa121b1b1cdb: Layer already exists
c56a290f12a1: Pushed
cc36311dc778: Layer already exists
113b91713f05: Layer already exists
71801edb7ad8: Layer already exists
84421186ab81: Layer already exists
a63e858116c8: Layer already exists
4f386c2: digest: sha256:0523b938fff0e9fc51f7a43cca25a3f58e0d358d6a12caf2ac7c711466899fd1 size: 856
```

| Публікація `demo` | Дайджест |
|---|---|
| перша | `sha256:0523b938fff0e9fc51f7a43cca25a3f58e0d358d6a12caf2ac7c711466899fd1` |
| друга | `sha256:f7c1c7b89c683ce565d7c6c24f8473846208ff07b964f7e177b950a6bde85c88` |

```
PS C:\Users\user\kpz\kpz-lab1> docker pull "${img}@$d1"
ghcr.io/flei-byte/kpz-app@sha256:0523b938fff0e9fc51f7a43cca25a3f58e0d358d6a12caf2ac7c711466899fd1: Pulling from flei-byte/kpz-app
Digest: sha256:0523b938fff0e9fc51f7a43cca25a3f58e0d358d6a12caf2ac7c711466899fd1
Status: Downloaded newer image for ghcr.io/flei-byte/kpz-app@sha256:0523b938fff0e9fc51f7a43cca25a3f58e0d358d6a12caf2ac7c711466899fd1
ghcr.io/flei-byte/kpz-app@sha256:0523b938fff0e9fc51f7a43cca25a3f58e0d358d6a12caf2ac7c711466899fd1
```

**Що отримає користувач за тегом demo і чому таке розгортання не відтворюване.**

> За тегом demo користувач отримає образ, на який тег вказує в момент завантаження, зараз це друга версія (sha256:f7c1c7b8...). Тег є змінним вказівником: після повторної публікації він почав вказувати на інший образ, хоча назва не змінилася. Тому те саме розгортання в різний час може запустити різний код. Дайджест обчислюється з вмісту образу, тож за ним завжди завантажується та сама версія.

---

## Питання, яке лишилось без відповіді

| | |
|---|---|
| Питання | Чому в конфігураціях А і Б контейнер зупинився приблизно за 3.4 с, хоча очікувалося близько 10 с? |
| До якого рядка звіту прив'язане | Завдання 6, таблиця, конфігурації А і Б, стовпець «Час зупинки, с» |
| Що зроблено, щоб відповісти | Порівняно виміри: в обох конфігураціях час майже однаковий (3.41 с) і код завершення 137, тобто контейнер зупинено через SIGKILL |
| Де зупинились | Не встановлено, звідки береться такий час очікування перед SIGKILL у цьому середовищі |

## Декларація використання ШІ

| Завдання | ШІ використовувався (так / ні) | Інструмент | Для чого |
|---|---|---|---|
| 0–1 | ні | - | - |
| 2 | так | Claude Sonnet 5.5 | код застосунку, Dockerfile, команди, пояснення |
| 3 | так | Claude Sonnet 5.5 | команди, прогнози, таблиця, пояснення |
| 4 | так | Claude Sonnet 5.5 | Dockerfile.multi, команди, таблиці |
| 5 | ні | - | - |
| 6 | так | Claude Sonnet 5.5 | команди, прогнози, таблиці, пояснення |
| 7 | ні | - | - |
| Текст звіту | ні | - | - |
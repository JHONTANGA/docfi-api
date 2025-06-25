
# Docfi | API
Este repositorio contiene el api rest del aplicativo.

## Instalación
Para llevar a cabo la instalación del Api | Backend se requiere lo siguiente:
* python 3.13.0 (o superior)
* mariaDB
A continuación se explicará paso a paso como instalar y montar el entorno de trabajo para el api y como ejecutar el servidor de desarrollo.
### 1: Clonado del Repositorio

Para obtener una copia del codigo se debe clonar este repositorio usando los siguientes comandos en una terminal:

#### 1.1. Crear y acceder a la carpeta en el computador:
Se debe acceder a la carpeta en la cual se va a clonar el proyecto

```bash
  cd ruta/de/la/carpeta
```
#### 1.2. Clonado del repositorio:
Para clonar el repositorio en la carpeta seleccionada se debe ejecutar el siguiente comando

```bash
  git clone https://github.com/somekindofyoniz/docfi-api.git
```    
#### 1.3. Acceder a la carpeta del proyecto:
Después de clonar el repositorio, muévete a la carpeta del proyecto recién creado, el cual se llamará docfiApi:
```bash
  cd ruta/de/la/carpeta/docfiApi
```
#### 1.4. Sincronizar cambios:
Para asegurarte de que tienes la versión más actualizada del proyecto, primero sincroniza los cambios con el servidor remoto. Esto se hace con el comando git fetch, que descarga cualquier actualización sin aplicarla aún a tus archivos locales.

```bash
  git fetch
```  
> Nota: git fetch es un método seguro para obtener actualizaciones del repositorio sin modificar los archivos en los que estés trabajando.

Si deseas integrar esos cambios de inmediato en tus archivos locales, puedes usar el comando git pull, que reemplazará cualquier cambio local en conflicto.

```bash
  git pull
```  
Para una rama en especifica:
```bash
  git pull origin nombre-rama
```  
### 2: Entorno Virtual de Python
Al trabajar en python se utilizan entornos virtuales, Un entorno virtual en Python es una herramienta que permite crear un espacio aislado donde se pueden instalar dependencias y bibliotecas específicas para un proyecto, sin afectar el sistema global. Sirve para gestionar versiones y paquetes de manera independiente, evitando conflictos entre proyectos.
#### 2.1 Creación del entorno virtual
En la carpeta raíz, se debe ejecutar el siguiente comando en la terminal:
```bash
python -m venv env
```
Con esto se creará una carpeta llamada env en el directorio del proyecto, al hacer esto, la estructura del proyecto debería verse similar a la siguiente:
```bash
docfiApi
├── apps/
│   ├── documentos/
│   ├── reportes/
│   ├── usuarios/
├── docfiapi/
│   ├── settings.py
├── env/
├──manage.py
```
#### 2.2 Activación del entorno virtual
Es de vital importancia activar el entorno virtual cuando se trabaje en el proyecto, ya que las dependencias irán instaladas en dicho entorno.
Para activar (o encender) el entorno se debe ejecutar el siguiente comando situandose en la capreta raiz:

En Windows:
```bash
.\env\Scripts\activate
```
En Max y Linux:
```bash
source env/bin/activate
```
Al activar el entorno virtual, la consola cambiará a un aspecto similar al siguiente:
```bash
(env) PS C:\Users\Kridley_\Desktop\sena\Proyecto formativo\API\docfiApi> |
```
Para salir de un entorno virtual se debe escribir lo siguiente:
```bash
deactivate
```
### 2: Creación de la base de datos basica
Se debe generar una base de datos y un usuario, destinados para que el API pueda trabajar, esta base de datos será para todos los apartados.

#### 2.1: Iniciar sesión con usuario root en la terminal de MariaDB
```bash
MySQL -u root
```
#### 2.2: Crear base de datos y usuario
Al entrar en la terminal se deben ingresar los comandos proporcionados internamente por su lider de equipo, esto debido a que contiene las credenciales de la base de datos.

Una vez ingresados dichos comandos la base de datos estará lista.

### 3: Archivo .env

El archivo .env es utilizado para almacenar datos que no pueden ser vistos por personas externas al proyecto, datos tales como credenciales y claves para generar tokens.

Docfi api necesita un archivo.env, el cual se debe ver de una forma similar al siguiente ejemplo:
```env
SECRET_KEY="django-insecure-XYZXYZXYZ"
DBNAME="xyz"
DBUSER="xyz"
DBPASSWORD="xyz"
DBHOST="host"
DBPORT="1234"
EMAIL_HOST_USER="uncorreo@correo.com"
EMAIL_HOST_PASSWORD="XYZXYZXYZXYZ
```
El lider de equipo proveerá el archivo con los datos reales.

Este archivo debe ponerse en la misma carpeta donde se ubica el archivo settings.py

## 4. Dependencias
Se necesitan las siguientes librerias de Python para el funcionamiento del API:
- Django
- Django Rest Framework
- Django Corsheaders
- PyMySQL
- Dotenv
- Simple JWT
- Pillow
- DRF YASG
#### 4.1 Instalación
Para instalar las librerías es necesario ubicarse en la carpeta raíz, en esta carpeta se encuentra el entorno virtual de python y el proyecto Django.

Para verificarlo se puede usar uno de los siguientes comandos:
```bash
ls
```
o en cmd
```bash
dir
```
El resultado debería ser similar al siguiente:
```bash
docfiApi
├── apps/
├── docfiapi/
├── env/
├──manage.py
```
Estando en la carpeta raiz (como se mostró en el paso anterior) se deben ejecutar los siguientes comandos:

RECUERDA: Se debe tener activado el entorno virtual
```bash
pip install django
pip install djangorestframework
pip install django-cors-headers
pip install PyMySQL
pip install python-dotenv
pip install djangorestframework-simplejwt
pip install pillow
pip install -U drf-yasg
```
### 5. Migraciones
Una vez todo se encuentre configurado será posible ejecutar migraciones, las cuales generarán la base de datos y permitirán el funcionamiento del api.
#### 5.1.1 ERROR DE TABLA AUDITORIA
IMPORTANTE: se debe comentar un fragmento de codigo ubicado en apps/auditoria/signals.py
para comentarlo se debe poner ''' antes y despues del codigo como se muestra en el siguiente ejemplo:
```python
'''
@receiver(post_save)
def registrar_creacion_actualizacion(sender, instance, created, **kwargs):
    if sender.__name__ == "Auditoria":
        return

    Auditoria = get_auditoria_model()
    if Auditoria is None:
        # manejando las mimgraciones 
        return

    usuario_actual = get_current_user()
    if isinstance(usuario_actual, AnonymousUser) or usuario_actual is None:
        usuario_actual = None

    Auditoria.objects.create(
        usuario=usuario_actual,
        accion='creado' if created else 'modificado',
        modelo_afectado=sender.__name__,
        id_objeto=instance.pk,
        datos=convertir_a_json_serializable(model_to_dict(instance))
    )
'''
```
UNA VEZ comentado, seguir con el proceso, en este punto la base de datos debe estar creada y en blanco.
#### 5.1.2 Generar migraciones
Para generar migraciones se debe acceder al terminal y ejecutar los siguientes comandos en la carpeta donde se encuentra el archivo manage.py (carpeta raiz), lo que se hace es generar las migraciones por cada uno de los modulos del api.
```bash
python manage.py makemigrations auditoria
python manage.py makemigrations documentos
python manage.py makemigrations metricas
python manage.py makemigrations pqrs
python manage.py makemigrations reportes
python manage.py makemigrations ticket
python manage.py makemigrations usuarios
```
#### 5.2.1 Aplicar las migraciones
Una vez se confirme que las migraciones se generaron es posible aplicarlas, al aplicar las migraciones se generará la base de datos con los ajustes establecidos en los modelos de cada modulo del proyecto.

```bash
python manage.py migrate
```
#### 5.2.2 Descomentar signal
Una vez las migraciones hayan sido exitosas, se debe contar con 18 tablas, si todo salió bien, ya se debe descomentar el fragmento de codigo (quitando los ''')
### 6. Ejecución
Una vez el proyecto esté listo, se debe ejecutar el siguiente comando para iniciar el servidor de desarrollo:
```bash
python manage.py runserver
```
Al hacer esto, se iniciará el servidor y será posible realizar peticiones localmente, se debe esperar una respuesta en la consola similar a la siguiente:
```bash
System check identified no issues (0 silenced).
Mes Día, Año - Hora
Django version 5.1.3, using settings 'docfiApi.settings'
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

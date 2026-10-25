# Proyecto Integradora
- Lira Saulo
- Paez Angel
- Perez Emely
- Rosales Ruth
- Simental Eliza

## Función de archivos
### code_integradora
es la carpeta donde vive el código en Python del proyecto

### db
es la carpeta donde vive el código de las tablas de la base de datos

### docs
es la carpeta donde viven los documentos de word, pdf u otros formatos que haya del proyecto, en ese hay una guia de instalación y un documento de word que contiene todo el proceso que se hizo desde la creación de la base de datos hasta la finalización de todo el proyecto.

### docker-compose.yml
es el archivo el cual levanta el contenedor docker, no se debe de modificar para nada a menos que se notifique al equipo.

### .env.example
ese muestra lo que tiene que llevar el archivo de .env, para saber cómo crear el archivo entra a la carpeta de docs y busca el documento pdf con el nombre "instalar mi proyecto".

### .gitignore
Evita que el archivo '.env' (con las contraseñas) se suba a GitHub. No lo borres ni lo edites sin avisar al equipo.

# Instalacion del concector de mysql.
## 1. Instalar lo que necesita Linux para crear entornos virtuales (pide tu contraseña)
sudo apt update
sudo apt install python3.14-venv -y

## 2. Entrar a la carpeta del proyecto
cd ~/proyecto-integradora

## 3. Crear y activar el entorno virtual
python3 -m venv venv
source venv/bin/activate

## 4. Instalar el conector de MySQL
pip install mysql-connector-python

## 5. Comprobar que quedó instalado (debe imprimir 26.10.0)
python -c "import mysql.connector; print(mysql.connector.__version__)"

# Instalacion de dotenv
source venv/bin/activate
pip install python-dotenv mysql-connector-python
#copea esos codigos 
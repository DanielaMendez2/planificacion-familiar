# Sistema de Planificación Familiar

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![PySide6](https://img.shields.io/badge/PySide6-41CD52?style=for-the-badge&logo=qt&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![ReportLab](https://img.shields.io/badge/ReportLab-B22222?style=for-the-badge)
![Windows](https://img.shields.io/badge/Windows-0078D6?style=for-the-badge)

## Descripción del proyecto

Sistema de escritorio desarrollado durante mi experiencia práctica profesional, orientado a la digitalización de los procesos de registro y gestión del programa de planificación familiar.

La aplicación integra ocho formularios digitales que permiten registrar, consultar, modificar y consolidar información, automatizando cálculos y facilitando la generación de informes diarios y mensuales.

El objetivo del sistema es reducir el trabajo manual, optimizar los tiempos de registro y minimizar los errores en la consolidación de información.

## Menú principal

![Menú principal](Capturas/Menu.jpeg)

## Características principales

- Interfaz gráfica de escritorio.
- Ocho formularios digitales.
- Almacenamiento local mediante SQLite.
- Registro, consulta, edición y eliminación de información.
- Cálculo automático de totales.
- Integración de información entre formularios.
- Consolidación de estadísticas mensuales.
- Administración de responsables.
- Validación de campos numéricos.
- Generación automatizada de reportes PDF.
- Funcionamiento sin conexión a Internet.

## Tecnologías utilizadas

| Tecnología | Implementación |
|---|---|
| Python | Programación y lógica del sistema |
| PySide6 | Desarrollo de interfaces gráficas |
| SQLite | Gestión de bases de datos |
| ReportLab | Generación de reportes PDF |
| PyInstaller | Creación de ejecutables |
| Git y GitHub | Control de versiones |

## Módulos del sistema

### 01. Formulario de captura

Consolidación mensual de información mediante la integración de registros provenientes de otros formularios.

![Formulario 1](Capturas/Formulario%201.jpeg)

![Formulario 1 - Segunda pantalla](Capturas/Formulario%201.1.jpeg)

### 02. Informe mensual de anticonceptivos

Gestión de entregas mensuales de anticonceptivos, existencias y ajustes correspondientes.

![Formulario 2](Capturas/Formulario%202.jpeg)

![Formulario 2 - Segunda pantalla](Capturas/Formulario%202.1.jpeg)

### 03. Registro diario de consultas médicas

Registro de consultas de inscripción, subsecuentes, morbilidad y fallas de métodos anticonceptivos.

![Formulario 3](Capturas/Formulario%203.jpeg)

### 04. Registro diario de entrega

Control diario de las entregas de anticonceptivos y consolidación automática de cantidades.

![Formulario 4](Capturas/Formulario%204.jpeg)

### 05. Informe mensual de realizaciones

Gestión y consolidación mensual de las actividades realizadas dentro del programa.

![Formulario 5](Capturas/Formulario%205.jpeg)

### 06. Tabulador diario de salud reproductiva

Registro diario de actividades relacionadas con consultas y métodos anticonceptivos.

![Formulario 6](Capturas/Formulario%206.jpeg)

### 07. Tabulador N.º 3

Control de métodos entregados, usuarias nuevas, usuarias activas y actividades de salud reproductiva.

![Formulario 7](Capturas/Formulario%207.jpeg)

### 08. Tabulador diario de planificación familiar

Registro de las actividades realizadas por el personal de enfermería.

![Formulario 8](Capturas/Formulario%208.jpeg)

## Instalación y ejecución

### Clonar el repositorio

```bash
git clone https://github.com/DanielaMendez2/planificacion-familiar.git
```

### Ingresar a la carpeta

```bash
cd planificacion-familiar
```

### Instalar las dependencias

```bash
python -m pip install -r requirements.txt
```

### Ejecutar el sistema

```bash
python main.py
```

## Versión de demostración

Esta versión ha sido adaptada para fines de demostración y presentación profesional.

Los nombres, códigos y responsables predeterminados son ficticios. El sistema genera una base de datos independiente de cualquier entorno institucional.

La contraseña de administración de responsables es `demo-local`, destinada exclusivamente a pruebas y demostraciones.

No se incluyen registros clínicos reales. El sistema debe utilizarse únicamente con datos ficticios. La distribución pública del código y los formatos está sujeta a la autorización correspondiente.

## Autora

**Daniela Abigail Méndez Rodríguez**

Ingeniería en Sistemas y Redes Informáticas

Universidad Gerardo Barrios | El Salvador

[Perfil de GitHub](https://github.com/DanielaMendez2)

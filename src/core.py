from __future__ import annotations
import re
from typing import Any
from openpyxl import Workbook
from email import policy
from email.parser import BytesParser

try:
    import pandas as pd  # type: ignore
except Exception:
    pd = None  # type: ignore
try:
    import matplotlib.pyplot as plt  # type: ignore
except Exception:
    plt = None  # type: ignore
try:
    import seaborn as sns  # type: ignore
except Exception:
    sns = None  # type: ignore


def limpiar_texto(texto: str) -> str:
    """Limpia caracteres especiales de una cadena de texto."""
    return texto.replace('=3D', '=').replace('=F1', 'ñ')


def extraer_ventas(texto: str) -> dict[str, float]:
    """Extrae las ventas por departamento de una cadena de texto."""
    ventas: dict[str, float] = {}
    texto = limpiar_texto(texto)
    if 'VENTAS POR DEPTO' not in texto:
        return ventas

    seccion = texto.split('VENTAS POR DEPTO', 1)[1]

    def normalizar_depto(nombre: str) -> str:
        # Colapsar espacios y limpiar puntos sueltos al final
        nombre = ' '.join(nombre.split()).strip().rstrip('.')
        # Corregir error común de tipeo "taza" -> "Tasa"
        nombre = re.sub(r'(?i)\btaza\b', 'Tasa', nombre)
        # "Tas." o "Tas" al final => "Tasa 0%"
        nombre = re.sub(r'(?i)\bTas\.?\s*$', 'Tasa 0%', nombre)
        # "Tasa ." (punto suelto) o "Tasa" al final => "Tasa 0%"
        nombre = re.sub(r'(?i)\bTasa\s*\.?\s*$', 'Tasa 0%', nombre)
        # Regla: "Tortillas De" => "Tortillas de Harina"
        if re.fullmatch(r'(?i)tortillas\s+de', nombre):
            return 'Tortillas de Harina'
        # Regla: "Tortillas" => "Tortillas de Maíz"
        if re.fullmatch(r'(?i)tortillas', nombre):
            return 'Tortillas de Maíz'
        return nombre

    for linea in seccion.strip().splitlines():
        linea = linea.strip()
        if 'TOTAL INGRESOS' in linea.upper() or 'VENTAS POR CLIENTE' in linea.upper():
            break

        # Normalizaciones de artefactos del correo
        # Ejemplos: "Abarrotes Tas.$1,501.00", "Holanda Tasa .$177.00", "Bimbo Tasa 0%$138.00"
        linea = linea.replace('\t', ' ').replace('  ', ' ')
        linea = linea.replace(' .', ' ').replace('Y .', 'Y ')

        # Captura nombre y monto con o sin espacio y con punto opcional antes de $
        match = re.match(r'^(.+?)\s*\.?\s*\$([\d,]+\.\d{2})\s*$', linea)
        if match:
            depto = normalizar_depto(match.group(1))
            monto = float(match.group(2).replace(',', ''))
            ventas[depto] = monto

    return ventas


def guardar_excel(datos: dict[str, float], ruta: str):
    """Guarda los datos de ventas en un archivo Excel."""
    wb = Workbook()
    ws = wb.active
    ws.title = 'Ventas por Departamento'
    ws.append(['Departamento', 'Total Ventas'])
    for depto, total in sorted(datos.items()):
        ws.append([depto, total])
    wb.save(ruta)


def crear_grafico_departamentos(df_ventas: Any, ruta_imagen: str):
    """Crea un gráfico de barras de ventas por departamento."""
    if pd is None or plt is None or sns is None:
        raise ImportError('Se requieren pandas, matplotlib y seaborn para generar gráficos.')
    df_ventas = df_ventas.sort_values(by='Total Ventas', ascending=False)
    sns.set_theme(style='whitegrid')
    fig, ax = plt.subplots(figsize=(12, 7))

    sns.barplot(x='Departamento', y='Total Ventas', data=df_ventas, palette='viridis', ax=ax)

    ax.set_title('Ventas por Departamento', fontsize=18, fontweight='bold')
    ax.set_xlabel('Departamento', fontsize=12)
    ax.set_ylabel('Ventas (MXN)', fontsize=12)
    plt.xticks(rotation=90, ha='right', fontsize=11)
    ax.tick_params(axis='y', labelsize=10)

    for p in ax.patches:
        ax.annotate(f"${p.get_height():,.2f}",
                    (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='bottom',
                    fontsize=9, color='black', rotation=90,
                    xytext=(0, 5), textcoords='offset points')

    plt.tight_layout()
    plt.savefig(ruta_imagen, dpi=300)
    plt.close(fig)


def crear_grafico_resumen(df_ventas: Any, df_impuestos: Any, ruta_imagen: str):
    """Crea un gráfico de barras apiladas de ventas e impuestos (resumen)."""
    if pd is None or plt is None or sns is None:
        raise ImportError('Se requieren pandas, matplotlib y seaborn para generar gráficos.')

    df = pd.merge(df_ventas, df_impuestos, on='Departamento', how='left')
    df['Tipo de Impuesto'].fillna('General', inplace=True)

    total_general = df_ventas['Total Ventas'].sum()
    total_ieps = df[df['Tipo de Impuesto'] == 'IEPS']['Total Ventas'].sum()
    total_iva = df[df['Tipo de Impuesto'] == 'IVA']['Total Ventas'].sum()
    total_otros = total_general - (total_ieps + total_iva)

    data_plot = pd.DataFrame({
        'Categoría': ['Total General', 'Total IEPS', 'Total IVA', 'Exento'],
        'Ventas': [total_general, total_ieps, total_iva, total_otros]
    })

    sns.set_theme(style='whitegrid')
    fig, ax = plt.subplots(figsize=(12, 7))

    sns.barplot(x='Categoría', y='Ventas', data=data_plot,
                palette=['#4CAF50', '#FF9800', '#2196F3', '#9E9E9E'], ax=ax)

    ax.set_title('Resumen de Ventas por Categoría de Impuesto', fontsize=18, fontweight='bold')
    ax.set_xlabel('Categoría', fontsize=12)
    ax.set_ylabel('Ventas (MXN)', fontsize=12)
    plt.xticks(rotation=0, ha='center', fontsize=11)
    ax.tick_params(axis='y', labelsize=10)

    for p in ax.patches:
        ax.annotate(f"${p.get_height():,.2f}",
                    (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='bottom',
                    fontsize=10, color='black', fontweight='bold')

    plt.tight_layout()
    plt.savefig(ruta_imagen, dpi=300)
    plt.close(fig)
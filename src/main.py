import os
import tkinter as tk
from tkinter import messagebox, filedialog
import pandas as pd
from src import core

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Totalizador 2.0")
        self.geometry("500x300") # Un poco más de alto para el texto
        self.configure(bg="#f0f0f0")

        self.ruta_excel_ventas = None
        self.ruta_excel_impuestos = None

        self._crear_widgets()

    def _crear_widgets(self):
        main_frame = tk.Frame(self, bg="#f0f0f0", padx=20, pady=20)
        main_frame.pack(expand=True, fill=tk.BOTH)

        instrucciones = (
            "Paso 1: Haz clic en [Generar Archivos] y selecciona tu carpeta de correos.\n\n"
            "Paso 2: Se crearán dos archivos Excel. Abre [Departamentos_Impuestos.xlsx] y \n"
            "          asigna un tipo de impuesto a cada departamento.\n\n"
            "Paso 3: Guarda los cambios en ese Excel y haz clic en [Generar Gráfico]."
        )
        
        lbl_instrucciones = tk.Label(main_frame, text=instrucciones, justify=tk.LEFT, bg="#f0f0f0", fg="#333")
        lbl_instrucciones.pack(pady=(0, 20))

        self.btn_generar_excel = tk.Button(main_frame, text="📊 Generar Archivos de Trabajo", command=self.generar_archivos, bg="#28a745", fg="white", font=("Arial", 12, "bold"))
        self.btn_generar_excel.pack(fill=tk.X, pady=5)

        self.btn_generar_grafico = tk.Button(main_frame, text="📈 Generar Gráfico", command=self.generar_grafico, bg="#007bff", fg="white", font=("Arial", 12, "bold"), state=tk.DISABLED)
        self.btn_generar_grafico.pack(fill=tk.X, pady=5)

    def generar_archivos(self):
        carpeta_eml = filedialog.askdirectory(title="Selecciona la carpeta con los archivos .eml")
        if not carpeta_eml:
            return

        try:
            archivos_eml = [f for f in os.listdir(carpeta_eml) if f.endswith('.eml')]
            if not archivos_eml:
                messagebox.showwarning("Sin archivos", "No se encontraron archivos .eml en la carpeta seleccionada.")
                return

            totales = {}
            for archivo in archivos_eml:
                ruta_completa = os.path.join(carpeta_eml, archivo)
                with open(ruta_completa, 'rb') as f:
                    mensaje = core.BytesParser(policy=core.policy.default).parse(f)
                    cuerpo = mensaje.get_body(preferencelist=('plain')).get_content()
                    ventas = core.extraer_ventas(cuerpo)
                    for depto, monto in ventas.items():
                        totales[depto] = totales.get(depto, 0) + monto
            
            if not totales:
                messagebox.showinfo("Sin datos", "No se encontraron datos de ventas en los correos.")
                return

            # Guardar archivo de ventas
            self.ruta_excel_ventas = os.path.join(carpeta_eml, "Totales_Ventas.xlsx")
            core.guardar_excel(totales, self.ruta_excel_ventas)

            # Crear y guardar archivo de configuración de impuestos
            self.ruta_excel_impuestos = os.path.join(carpeta_eml, "Departamentos_Impuestos.xlsx")
            departamentos = sorted(list(totales.keys()))
            df_impuestos = pd.DataFrame({
                'Departamento': departamentos,
                'Tipo de Impuesto': '' # Columna vacía para que el usuario llene
            })
            df_impuestos.to_excel(self.ruta_excel_impuestos, index=False)

            messagebox.showinfo("Archivos Creados", 
                                f"Se crearon dos archivos en la carpeta seleccionada:\n\n"
                                f"1. Totales_Ventas.xlsx\n"
                                f"2. Departamentos_Impuestos.xlsx\n\n"
                                f"Por favor, abre el segundo archivo y asigna un tipo de impuesto a cada departamento antes de generar el gráfico.")
            
            os.startfile(self.ruta_excel_impuestos) # Abrir para facilitar la edición
            self.btn_generar_grafico.config(state=tk.NORMAL)

        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error al procesar los archivos: {e}")

    def generar_grafico(self):
        if not self.ruta_excel_ventas or not self.ruta_excel_impuestos:
            messagebox.showerror("Error", "Primero debes generar los archivos de trabajo.")
            return

        try:
            # Pedir al usuario que confirme que ha guardado el archivo de impuestos
            if not messagebox.askyesno("Confirmación", "¿Ya llenaste y guardaste el archivo 'Departamentos_Impuestos.xlsx'?"):
                messagebox.showinfo("Acción cancelada", "Por favor, guarda tus cambios en el archivo de impuestos y vuelve a intentarlo.")
                return

            df_ventas = pd.read_excel(self.ruta_excel_ventas)
            df_impuestos = pd.read_excel(self.ruta_excel_impuestos, dtype={'Tipo de Impuesto': str})

            # Generar gráfico de departamentos
            ruta_imagen_departamentos = os.path.join(os.path.dirname(self.ruta_excel_ventas), "grafico_ventas_departamentos.png")
            core.crear_grafico_departamentos(df_ventas, ruta_imagen_departamentos)

            # Generar gráfico de resumen
            ruta_imagen_resumen = os.path.join(os.path.dirname(self.ruta_excel_ventas), "grafico_ventas_resumen.png")
            core.crear_grafico_resumen(df_ventas, df_impuestos, ruta_imagen_resumen)

            messagebox.showinfo("Éxito",
                                f"Gráficos guardados en:\n{ruta_imagen_departamentos}\n{ruta_imagen_resumen}")
            os.startfile(ruta_imagen_departamentos)
            os.startfile(ruta_imagen_resumen)

        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error al generar el gráfico: {e}")

if __name__ == "__main__":
    app = App()
    app.mainloop()


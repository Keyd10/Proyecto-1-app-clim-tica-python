

"""Interfaz gráfica de EcoClima.
La lógica de negocio se delega a los módulos del proyecto.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

import almacenamiento
import validaciones
import alertas
import openmeteo


class EcoClimaApp:

    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("EcoClima - Gestión meteorológica")
        self.ventana.geometry("1100x720")
        self.ventana.minsize(900, 600)
        self.ventana.configure(bg="#F1F5F9")

        # Los datos y las zonas proceden de sus respectivos módulos.
        self.datos = almacenamiento.cargar_datos()
        self.zonas = validaciones.cargar_zonas()

        self.color_principal = "#164E63"
        self.color_secundario = "#0F766E"
        self.color_fondo = "#F1F5F9"

        self.crear_estilos()
        self.crear_estructura()
        self.mostrar_inicio()

    # --------------------------------------------------
    # ESTILOS
    # --------------------------------------------------

    def crear_estilos(self):
        estilo = ttk.Style()
        estilo.theme_use("clam")

        estilo.configure(
            "Treeview",
            background="white",
            foreground="#1E293B",
            rowheight=30,
            fieldbackground="white",
            font=("Arial", 10)
        )

        estilo.configure(
            "Treeview.Heading",
            background=self.color_principal,
            foreground="white",
            font=("Arial", 10, "bold")
        )

        estilo.map(
            "Treeview",
            background=[("selected", "#99F6E4")],
            foreground=[("selected", "#134E4A")]
        )

        estilo.configure("TCombobox", padding=6)

    # --------------------------------------------------
    # ESTRUCTURA GENERAL
    # --------------------------------------------------

    def crear_estructura(self):
        contenedor = tk.Frame(
            self.ventana,
            bg=self.color_fondo
        )
        contenedor.pack(fill="both", expand=True)

        self.menu = tk.Frame(
            contenedor,
            bg=self.color_principal,
            width=230
        )
        self.menu.pack(side="left", fill="y")
        self.menu.pack_propagate(False)

        tk.Label(
            self.menu,
            text="ECOCLIMA",
            bg=self.color_principal,
            fg="white",
            font=("Arial", 21, "bold")
        ).pack(pady=(30, 5))

        tk.Label(
            self.menu,
            text="Gestión meteorológica",
            bg=self.color_principal,
            fg="#CBD5E1",
            font=("Arial", 9)
        ).pack(pady=(0, 30))

        opciones = [
            ("Inicio", self.mostrar_inicio),
            ("Registrar medición", self.mostrar_registro),
            ("Histórico", self.mostrar_historico),
            ("Consultar por zona", self.mostrar_zona),
            ("Open-Meteo", self.mostrar_openmeteo),
        ]

        for texto, accion in opciones:
            tk.Button(
                self.menu,
                text=texto,
                command=accion,
                bg=self.color_principal,
                fg="white",
                activebackground=self.color_secundario,
                activeforeground="white",
                relief="flat",
                anchor="w",
                padx=25,
                pady=14,
                font=("Arial", 11),
                cursor="hand2"
            ).pack(fill="x")

        tk.Label(
            self.menu,
            text="EcoClima | Proyecto Python",
            bg=self.color_principal,
            fg="#CBD5E1",
            font=("Arial", 8)
        ).pack(side="bottom", pady=20)

        self.contenido = tk.Frame(
            contenedor,
            bg=self.color_fondo
        )
        self.contenido.pack(
            side="right",
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

    def limpiar_contenido(self):
        for widget in self.contenido.winfo_children():
            widget.destroy()

    def crear_titulo(self, titulo, descripcion=""):
        tk.Label(
            self.contenido,
            text=titulo,
            bg=self.color_fondo,
            fg=self.color_principal,
            font=("Arial", 22, "bold")
        ).pack(anchor="w", pady=(0, 5))

        if descripcion:
            tk.Label(
                self.contenido,
                text=descripcion,
                bg=self.color_fondo,
                fg="#64748B",
                font=("Arial", 10)
            ).pack(anchor="w", pady=(0, 20))

    def crear_boton(self, padre, texto, accion):
        return tk.Button(
            padre,
            text=texto,
            command=accion,
            bg=self.color_secundario,
            fg="white",
            activebackground="#115E59",
            activeforeground="white",
            relief="flat",
            padx=16,
            pady=9,
            font=("Arial", 10, "bold"),
            cursor="hand2"
        )

    def actualizar_datos(self):
        """Recarga los datos desde el módulo de almacenamiento."""
        self.datos = almacenamiento.cargar_datos()

    # --------------------------------------------------
    # INICIO
    # --------------------------------------------------

    def mostrar_inicio(self):
        self.actualizar_datos()
        self.limpiar_contenido()

        self.crear_titulo(
            "Panel principal",
            "Bienvenido a la aplicación de gestión meteorológica EcoClima."
        )

        total = len(self.datos)

        zonas_registradas = len({
            registro["zona"] for registro in self.datos
        })

        total_alertas = sum(
            len(alertas.evaluar_alertas(registro))
            for registro in self.datos
        )

        tarjetas = tk.Frame(
            self.contenido,
            bg=self.color_fondo
        )
        tarjetas.pack(fill="x", pady=20)

        indicadores = [
            ("Mediciones registradas", total),
            ("Zonas con mediciones", zonas_registradas),
            ("Alertas detectadas", total_alertas),
        ]

        for titulo, valor in indicadores:
            tarjeta = tk.Frame(
                tarjetas,
                bg="white",
                padx=25,
                pady=25,
                highlightbackground="#CBD5E1",
                highlightthickness=1
            )
            tarjeta.pack(
                side="left",
                fill="both",
                expand=True,
                padx=8
            )

            tk.Label(
                tarjeta,
                text=str(valor),
                bg="white",
                fg=self.color_secundario,
                font=("Arial", 26, "bold")
            ).pack()

            tk.Label(
                tarjeta,
                text=titulo,
                bg="white",
                fg="#475569",
                font=("Arial", 10)
            ).pack(pady=(8, 0))

        tk.Label(
            self.contenido,
            text="Accesos rápidos",
            bg=self.color_fondo,
            fg=self.color_principal,
            font=("Arial", 15, "bold")
        ).pack(anchor="w", pady=(30, 15))

        self.crear_boton(
            self.contenido,
            "Registrar nueva medición",
            self.mostrar_registro
        ).pack(anchor="w", pady=5)

        self.crear_boton(
            self.contenido,
            "Consultar histórico",
            self.mostrar_historico
        ).pack(anchor="w", pady=5)

        self.crear_boton(
            self.contenido,
            "Consultar Open-Meteo",
            self.mostrar_openmeteo
        ).pack(anchor="w", pady=5)

    # --------------------------------------------------
    # REGISTRO
    # --------------------------------------------------

    def mostrar_registro(self):
        self.limpiar_contenido()

        self.crear_titulo(
            "Registrar medición",
            "Introduce los datos meteorológicos de una zona."
        )

        formulario = tk.Frame(
            self.contenido,
            bg="white",
            padx=30,
            pady=25
        )
        formulario.pack(anchor="nw", fill="x")

        campos = {}

        etiquetas = [
            ("Fecha (YYYY-MM-DD)", "fecha"),
            ("Zona", "zona"),
            ("Temperatura (°C)", "temperatura"),
            ("Humedad (%)", "humedad"),
            ("Viento (km/h)", "viento"),
            ("Lluvia (mm)", "lluvia"),
        ]

        for fila, (etiqueta, campo) in enumerate(etiquetas):
            tk.Label(
                formulario,
                text=etiqueta,
                bg="white",
                fg="#334155",
                font=("Arial", 10, "bold")
            ).grid(
                row=fila,
                column=0,
                sticky="w",
                padx=10,
                pady=10
            )

            if campo == "zona":
                entrada = ttk.Combobox(
                    formulario,
                    values=self.zonas,
                    state="readonly",
                    width=35
                )
                if self.zonas:
                    entrada.set(self.zonas[0])
            else:
                entrada = ttk.Entry(formulario, width=38)

                if campo == "fecha":
                    entrada.insert(0, date.today().isoformat())

            entrada.grid(row=fila, column=1, padx=10, pady=10)
            campos[campo] = entrada

        def guardar():
            try:
                fecha = campos["fecha"].get().strip()
                zona = campos["zona"].get().strip()

                # Validaciones delegadas a validaciones.py
                if not validaciones.validar_fecha(fecha):
                    raise ValueError("La fecha introducida no es válida.")

                if not validaciones.validar_zona(zona):
                    raise ValueError("Selecciona una zona válida.")

                registro = {
                    "fecha": fecha,
                    "zona": zona
                }

                funciones_validacion = {
                    "temperatura": validaciones.validar_temperatura,
                    "humedad": validaciones.validar_humedad,
                    "viento": validaciones.validar_viento,
                    "lluvia": validaciones.validar_lluvia,
                }

                for campo, funcion in funciones_validacion.items():
                    try:
                        valor = float(campos[campo].get().strip())
                    except ValueError:
                        raise ValueError(
                            f"Introduce un número válido para {campo}."
                        )

                    if not funcion(valor):
                        raise ValueError(
                            f"El valor de {campo} está fuera del rango permitido."
                        )

                    registro[campo] = valor

                # Almacenamiento delegado a almacenamiento.py
                resultado = almacenamiento.agregar_registro(
                    self.datos,
                    registro
                )

                if resultado:
                    messagebox.showinfo(
                        "Registro guardado",
                        "La medición se ha guardado correctamente."
                    )

                    # Evaluación delegada a alertas.py
                    avisos = alertas.evaluar_alertas(registro)

                    if avisos:
                        messagebox.showwarning(
                            "Alertas meteorológicas",
                            "\n".join(avisos)
                        )

                    self.mostrar_inicio()

                else:
                    messagebox.showerror(
                        "Error",
                        "No se pudo guardar el registro."
                    )

            except almacenamiento.RegistroDuplicadoError as error:
                messagebox.showwarning("Registro duplicado", str(error))

            except (ValueError, KeyError, TypeError) as error:
                messagebox.showerror("Datos incorrectos", str(error))

        self.crear_boton(
            formulario,
            "Guardar medición",
            guardar
        ).grid(
            row=len(etiquetas),
            column=1,
            sticky="e",
            padx=10,
            pady=20
        )

    # --------------------------------------------------
    # TABLA DE REGISTROS
    # --------------------------------------------------

    def crear_tabla(self, padre):
        columnas = (
            "fecha",
            "zona",
            "temperatura",
            "humedad",
            "viento",
            "lluvia"
        )

        tabla = ttk.Treeview(
            padre,
            columns=columnas,
            show="headings",
            height=14
        )

        encabezados = {
            "fecha": "Fecha",
            "zona": "Zona",
            "temperatura": "Temperatura",
            "humedad": "Humedad",
            "viento": "Viento",
            "lluvia": "Lluvia"
        }

        anchos = {
            "fecha": 100,
            "zona": 180,
            "temperatura": 110,
            "humedad": 100,
            "viento": 100,
            "lluvia": 100
        }

        for campo in columnas:
            tabla.heading(campo, text=encabezados[campo])
            tabla.column(
                campo,
                width=anchos[campo],
                anchor="center"
            )

        tabla.pack(fill="both", expand=True, pady=15)
        return tabla

    def rellenar_tabla(self, tabla, registros):
        for elemento in tabla.get_children():
            tabla.delete(elemento)

        for indice, registro in enumerate(registros):
            valores = tuple(
                registro.get(campo, "")
                for campo in (
                    "fecha",
                    "zona",
                    "temperatura",
                    "humedad",
                    "viento",
                    "lluvia"
                )
            )

            tabla.insert(
                "",
                "end",
                iid=str(indice),
                values=valores
            )

    # --------------------------------------------------
    # HISTÓRICO
    # --------------------------------------------------

    def mostrar_historico(self):
        self.actualizar_datos()
        self.limpiar_contenido()

        self.crear_titulo(
            "Histórico meteorológico",
            "Consulta todas las mediciones almacenadas."
        )

        tabla = self.crear_tabla(self.contenido)
        self.rellenar_tabla(tabla, self.datos)

        botones = tk.Frame(
            self.contenido,
            bg=self.color_fondo
        )
        botones.pack(anchor="w", pady=10)

        self.crear_boton(
            botones,
            "Modificar registro",
            lambda: self.seleccionar_registro(tabla, "modificar")
        ).pack(side="left", padx=5)

        self.crear_boton(
            botones,
            "Eliminar registro",
            lambda: self.seleccionar_registro(tabla, "borrar")
        ).pack(side="left", padx=5)

        self.crear_boton(
            botones,
            "Actualizar",
            self.mostrar_historico
        ).pack(side="left", padx=5)

    def seleccionar_registro(self, tabla, accion):
        seleccion = tabla.selection()

        if not seleccion:
            messagebox.showwarning(
                "Selección necesaria",
                "Selecciona un registro de la tabla."
            )
            return

        indice = int(seleccion[0])

        if accion == "modificar":
            self.mostrar_modificacion(indice)

        elif accion == "borrar":
            self.eliminar_registro(indice)

    # --------------------------------------------------
    # MODIFICAR REGISTRO
    # --------------------------------------------------

    def mostrar_modificacion(self, indice):
        registro = self.datos[indice]

        ventana = tk.Toplevel(self.ventana)
        ventana.title("Modificar medición")
        ventana.geometry("430x400")
        ventana.resizable(False, False)
        ventana.grab_set()

        tk.Label(
            ventana,
            text="Modificar registro",
            font=("Arial", 16, "bold")
        ).pack(pady=15)

        tk.Label(
            ventana,
            text="Campo que deseas modificar:"
        ).pack(pady=5)

        campos = (
            "fecha",
            "zona",
            "temperatura",
            "humedad",
            "viento",
            "lluvia"
        )

        campo_var = tk.StringVar(value="temperatura")

        combo = ttk.Combobox(
            ventana,
            textvariable=campo_var,
            values=campos,
            state="readonly",
            width=30
        )
        combo.pack(pady=10)

        tk.Label(ventana, text="Nuevo valor:").pack(pady=5)

        entrada = ttk.Entry(ventana, width=35)
        entrada.pack(pady=10)

        valor_actual = tk.Label(ventana, text="")
        valor_actual.pack(pady=5)

        def actualizar_valor(event=None):
            campo = campo_var.get()

            valor_actual.config(
                text=f"Valor actual: {registro.get(campo, '')}"
            )

            entrada.delete(0, "end")
            entrada.insert(0, str(registro.get(campo, "")))

        combo.bind("<<ComboboxSelected>>", actualizar_valor)
        actualizar_valor()

        def guardar_cambio():
            campo = campo_var.get()
            valor = entrada.get().strip()

            try:
                # Validaciones delegadas a validaciones.py
                if campo == "fecha":
                    if not validaciones.validar_fecha(valor):
                        raise ValueError("La fecha no es válida.")

                elif campo == "zona":
                    if not validaciones.validar_zona(valor):
                        raise ValueError("La zona no es válida.")

                else:
                    validadores = {
                        "temperatura": validaciones.validar_temperatura,
                        "humedad": validaciones.validar_humedad,
                        "viento": validaciones.validar_viento,
                        "lluvia": validaciones.validar_lluvia
                    }

                    try:
                        valor = float(valor)
                    except ValueError:
                        raise ValueError("Introduce un valor numérico.")

                    if not validadores[campo](valor):
                        raise ValueError(
                            "El valor está fuera del rango permitido."
                        )

                # Modificación delegada a almacenamiento.py
                resultado = almacenamiento.modificar_registro(
                    self.datos,
                    indice,
                    campo,
                    valor
                )

                if resultado:
                    messagebox.showinfo(
                        "Modificación",
                        "Registro actualizado correctamente."
                    )
                    ventana.destroy()
                    self.mostrar_historico()
                else:
                    messagebox.showerror(
                        "Error",
                        "No se pudo guardar la modificación."
                    )

            except almacenamiento.RegistroDuplicadoError as error:
                messagebox.showwarning("Registro duplicado", str(error))

            except (ValueError, IndexError) as error:
                messagebox.showerror("Error", str(error))

        self.crear_boton(
            ventana,
            "Guardar cambios",
            guardar_cambio
        ).pack(pady=20)

    # --------------------------------------------------
    # ELIMINAR REGISTRO
    # --------------------------------------------------

    def eliminar_registro(self, indice):
        registro = self.datos[indice]

        confirmar = messagebox.askyesno(
            "Confirmar eliminación",
            "¿Deseas eliminar este registro?\n\n"
            f"Fecha: {registro['fecha']}\n"
            f"Zona: {registro['zona']}"
        )

        if not confirmar:
            return

        try:
            # Eliminación delegada a almacenamiento.py
            resultado = almacenamiento.borrar_registro(
                self.datos,
                indice
            )

            if resultado:
                messagebox.showinfo(
                    "Eliminación",
                    "El registro se ha eliminado correctamente."
                )
                self.mostrar_historico()
            else:
                messagebox.showerror(
                    "Error",
                    "No se pudo eliminar el registro."
                )

        except (ValueError, IndexError, OSError) as error:
            messagebox.showerror("Error", str(error))

    # --------------------------------------------------
    # CONSULTA POR ZONA
    # --------------------------------------------------

    def mostrar_zona(self):
        self.actualizar_datos()
        self.limpiar_contenido()

        self.crear_titulo(
            "Consulta por zona geográfica",
            "Selecciona una zona para consultar sus mediciones."
        )

        controles = tk.Frame(
            self.contenido,
            bg=self.color_fondo
        )
        controles.pack(anchor="w", pady=10)

        zona_var = tk.StringVar()

        combo = ttk.Combobox(
            controles,
            textvariable=zona_var,
            values=self.zonas,
            state="readonly",
            width=35
        )
        combo.pack(side="left", padx=5)

        if self.zonas:
            combo.set(self.zonas[0])

        tabla = self.crear_tabla(self.contenido)

        def consultar():
            zona = zona_var.get()

            # Validación delegada a validaciones.py
            if not validaciones.validar_zona(zona):
                messagebox.showwarning(
                    "Zona incorrecta",
                    "Selecciona una zona válida."
                )
                return

            # Filtrado delegado a almacenamiento.py
            registros = almacenamiento.filtrar_por_zona(
                self.datos,
                zona
            )

            self.rellenar_tabla(tabla, registros)

            if not registros:
                messagebox.showinfo(
                    "Consulta",
                    "No existen mediciones para esta zona."
                )

        self.crear_boton(
            controles,
            "Consultar",
            consultar
        ).pack(side="left", padx=5)

    # --------------------------------------------------
    # OPEN-METEO
    # --------------------------------------------------

    def mostrar_openmeteo(self):
        self.limpiar_contenido()

        self.crear_titulo(
            "Consulta Open-Meteo",
            "Consulta el histórico meteorológico de una localidad."
        )

        formulario = tk.Frame(
            self.contenido,
            bg="white",
            padx=25,
            pady=20
        )
        formulario.pack(fill="x", anchor="nw")

        tk.Label(
            formulario,
            text="Ciudad o municipio:"
        ).grid(row=0, column=0, sticky="w", pady=8)

        ciudad = ttk.Entry(formulario, width=35)
        ciudad.grid(row=0, column=1, padx=10, pady=8)
        ciudad.insert(0, "Madrid")

        tk.Label(
            formulario,
            text="Fecha inicio (YYYY-MM-DD):"
        ).grid(row=1, column=0, sticky="w", pady=8)

        fecha_inicio = ttk.Entry(formulario, width=35)
        fecha_inicio.grid(row=1, column=1, padx=10, pady=8)
        fecha_inicio.insert(0, "2025-01-01")

        tk.Label(
            formulario,
            text="Fecha fin (YYYY-MM-DD):"
        ).grid(row=2, column=0, sticky="w", pady=8)

        fecha_fin = ttk.Entry(formulario, width=35)
        fecha_fin.grid(row=2, column=1, padx=10, pady=8)
        fecha_fin.insert(0, date.today().isoformat())

        tabla = self.crear_tabla(self.contenido)

        estado = tk.Label(
            self.contenido,
            text="",
            bg=self.color_fondo,
            fg="#475569"
        )
        estado.pack(anchor="w")

        def consultar():
            localidad = ciudad.get().strip()
            inicio = fecha_inicio.get().strip()
            fin = fecha_fin.get().strip()

            # Validaciones delegadas a validaciones.py
            if not validaciones.validar_ciudad(localidad):
                messagebox.showwarning(
                    "Ciudad incorrecta",
                    "Introduce un nombre de ciudad válido."
                )
                return

            if (
                not validaciones.validar_fecha(inicio)
                or not validaciones.validar_fecha(fin)
            ):
                messagebox.showwarning(
                    "Fechas incorrectas",
                    "Comprueba las fechas y utiliza YYYY-MM-DD."
                )
                return

            if inicio > fin:
                messagebox.showwarning(
                    "Fechas incorrectas",
                    "La fecha inicial no puede ser posterior a la final."
                )
                return

            estado.config(text="Consultando Open-Meteo...")
            self.ventana.update_idletasks()

            try:
                # Consulta delegada a openmeteo.py
                resultado = openmeteo.obtener_datos_openmeteo(
                    localidad,
                    inicio,
                    fin
                )

                if resultado is None:
                    estado.config(
                        text="No se han obtenido datos."
                    )
                    return

                daily = resultado.get("daily", {})

                campos_api = (
                    "time",
                    "temperature_2m_mean",
                    "relative_humidity_2m_mean",
                    "wind_speed_10m_max",
                    "precipitation_sum"
                )

                if not all(
                    isinstance(daily.get(campo), list)
                    for campo in campos_api
                ):
                    estado.config(
                        text="La respuesta de Open-Meteo está incompleta."
                    )
                    return

                if not all(
                    len(daily[campo]) == len(daily["time"])
                    for campo in campos_api
                ):
                    estado.config(
                        text="Los datos recibidos no tienen el mismo tamaño."
                    )
                    return

                for elemento in tabla.get_children():
                    tabla.delete(elemento)

                for fila in zip(
                    daily["time"],
                    daily["temperature_2m_mean"],
                    daily["relative_humidity_2m_mean"],
                    daily["wind_speed_10m_max"],
                    daily["precipitation_sum"]
                ):
                    fecha, temperatura, humedad, viento, lluvia = fila

                    valores = (
                        fecha,
                        localidad,
                        temperatura if temperatura is not None else "N/D",
                        humedad if humedad is not None else "N/D",
                        viento if viento is not None else "N/D",
                        lluvia if lluvia is not None else "N/D"
                    )

                    tabla.insert("", "end", values=valores)

                estado.config(
                    text=f"Consulta finalizada. Registros obtenidos: "
                    f"{len(daily['time'])}"
                )

            except Exception as error:
                estado.config(text="Error durante la consulta.")
                messagebox.showerror(
                    "Error Open-Meteo",
                    str(error)
                )

        self.crear_boton(
            formulario,
            "Consultar datos",
            consultar
        ).grid(row=3, column=1, sticky="e", pady=15)


# --------------------------------------------------
# EJECUCIÓN
# --------------------------------------------------

if __name__ == "__main__":
    ventana = tk.Tk()
    aplicacion = EcoClimaApp(ventana)
    ventana.mainloop()

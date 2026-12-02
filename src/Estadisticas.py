from tkinter import Toplevel, Label, Frame

def mostrar_estadisticas(arbol_abb, arbol_abbm3):
    ventana = Toplevel()
    ventana.title("Estadísticas de Árboles")
    ventana.configure(bg="white")

    marco = Frame(ventana, bg="white", padx=10, pady=10)
    marco.pack()

    encabezados = ["Métrica", "ABB", "ABBm3"]

    def obtener_balance(arbol):
        if hasattr(arbol, "balance"):
            return arbol.balance()
        elif hasattr(arbol, "factor_equilibrio"):
            return arbol.factor_equilibrio()
        return "N/A"

    try:
        datos = [
            ["Número de nodos", arbol_abb.contar_nodos(), arbol_abbm3.contar_nodos()],
            ["Altura", arbol_abb.altura(), arbol_abbm3.altura()],
            ["Balance (raíz)", obtener_balance(arbol_abb), obtener_balance(arbol_abbm3)],
        ]
    except Exception as e:
        datos = [["Error", str(e), "Verifica métodos"]]

    # Encabezados
    for col, texto in enumerate(encabezados):
        Label(marco, text=texto, font=("Arial", 10, "bold"),
              bg="#eeeeee", padx=10, pady=5, width=20, anchor="w").grid(row=0, column=col, sticky="w")

    # Datos
    for fila, fila_datos in enumerate(datos, start=1):
        for col, valor in enumerate(fila_datos):
            Label(marco, text=str(valor), font=("Arial", 10),
                  bg="white", padx=10, pady=5, width=20, anchor="w").grid(row=fila, column=col, sticky="w")

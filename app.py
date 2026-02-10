import json
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas

APP_DIR = Path(__file__).resolve().parent
DATA_DIR = APP_DIR / "cotizaciones"
DATA_DIR.mkdir(exist_ok=True)


@dataclass
class ItemCotizacion:
    descripcion: str
    cantidad: float
    precio_unitario: float

    @property
    def subtotal(self) -> float:
        return self.cantidad * self.precio_unitario


class AppCotizador:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("FacturadorPro - Cotizaciones")
        self.root.geometry("980x640")

        self.items: list[ItemCotizacion] = []

        self._build_header()
        self._build_item_form()
        self._build_table()
        self._build_totals()
        self._build_actions()

        self._set_quote_number()

    def _build_header(self) -> None:
        frame = ttk.LabelFrame(self.root, text="Datos de la cotización")
        frame.pack(fill="x", padx=10, pady=8)

        self.var_numero = tk.StringVar()
        self.var_fecha = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        self.var_cliente = tk.StringVar()
        self.var_contacto = tk.StringVar()

        ttk.Label(frame, text="No. Cotización:").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        ttk.Entry(frame, textvariable=self.var_numero, width=25).grid(row=0, column=1, padx=6, pady=6)

        ttk.Label(frame, text="Fecha:").grid(row=0, column=2, padx=6, pady=6, sticky="w")
        ttk.Entry(frame, textvariable=self.var_fecha, width=18).grid(row=0, column=3, padx=6, pady=6)

        ttk.Label(frame, text="Cliente:").grid(row=1, column=0, padx=6, pady=6, sticky="w")
        ttk.Entry(frame, textvariable=self.var_cliente, width=40).grid(row=1, column=1, columnspan=2, padx=6, pady=6, sticky="we")

        ttk.Label(frame, text="Contacto:").grid(row=1, column=3, padx=6, pady=6, sticky="w")
        ttk.Entry(frame, textvariable=self.var_contacto, width=25).grid(row=1, column=4, padx=6, pady=6)

        frame.columnconfigure(1, weight=1)
        frame.columnconfigure(2, weight=1)

    def _build_item_form(self) -> None:
        frame = ttk.LabelFrame(self.root, text="Agregar producto/servicio")
        frame.pack(fill="x", padx=10, pady=6)

        self.var_desc = tk.StringVar()
        self.var_cant = tk.StringVar(value="1")
        self.var_precio = tk.StringVar(value="0")

        ttk.Label(frame, text="Descripción").grid(row=0, column=0, padx=6, pady=6, sticky="w")
        ttk.Entry(frame, textvariable=self.var_desc, width=52).grid(row=0, column=1, padx=6, pady=6, sticky="we")

        ttk.Label(frame, text="Cantidad").grid(row=0, column=2, padx=6, pady=6, sticky="w")
        ttk.Entry(frame, textvariable=self.var_cant, width=10).grid(row=0, column=3, padx=6, pady=6)

        ttk.Label(frame, text="Precio Unitario").grid(row=0, column=4, padx=6, pady=6, sticky="w")
        ttk.Entry(frame, textvariable=self.var_precio, width=12).grid(row=0, column=5, padx=6, pady=6)

        ttk.Button(frame, text="Agregar", command=self.agregar_item).grid(row=0, column=6, padx=6, pady=6)
        ttk.Button(frame, text="Eliminar seleccionado", command=self.eliminar_item).grid(row=0, column=7, padx=6, pady=6)

        frame.columnconfigure(1, weight=1)

    def _build_table(self) -> None:
        frame = ttk.Frame(self.root)
        frame.pack(fill="both", expand=True, padx=10, pady=6)

        cols = ("descripcion", "cantidad", "precio_unitario", "subtotal")
        self.tabla = ttk.Treeview(frame, columns=cols, show="headings")

        self.tabla.heading("descripcion", text="Descripción")
        self.tabla.heading("cantidad", text="Cantidad")
        self.tabla.heading("precio_unitario", text="Precio Unitario")
        self.tabla.heading("subtotal", text="Subtotal")

        self.tabla.column("descripcion", width=420)
        self.tabla.column("cantidad", width=90, anchor="e")
        self.tabla.column("precio_unitario", width=130, anchor="e")
        self.tabla.column("subtotal", width=130, anchor="e")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scrollbar.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def _build_totals(self) -> None:
        frame = ttk.LabelFrame(self.root, text="Totales")
        frame.pack(fill="x", padx=10, pady=6)

        self.var_impuesto = tk.StringVar(value="16")
        self.var_subtotal = tk.StringVar(value="0.00")
        self.var_total = tk.StringVar(value="0.00")

        ttk.Label(frame, text="Impuesto (%)").grid(row=0, column=0, padx=6, pady=6)
        impuesto_entry = ttk.Entry(frame, textvariable=self.var_impuesto, width=8)
        impuesto_entry.grid(row=0, column=1, padx=6, pady=6)
        impuesto_entry.bind("<KeyRelease>", lambda _e: self.recalcular_totales())

        ttk.Label(frame, text="Subtotal:").grid(row=0, column=2, padx=6, pady=6)
        ttk.Label(frame, textvariable=self.var_subtotal, width=16).grid(row=0, column=3, padx=6, pady=6)

        ttk.Label(frame, text="Total:").grid(row=0, column=4, padx=6, pady=6)
        ttk.Label(frame, textvariable=self.var_total, width=16).grid(row=0, column=5, padx=6, pady=6)

    def _build_actions(self) -> None:
        frame = ttk.Frame(self.root)
        frame.pack(fill="x", padx=10, pady=10)

        ttk.Button(frame, text="Guardar cotización (JSON)", command=self.guardar_json).pack(side="left", padx=5)
        ttk.Button(frame, text="Cargar cotización", command=self.cargar_json).pack(side="left", padx=5)
        ttk.Button(frame, text="Exportar a PDF", command=self.exportar_pdf).pack(side="left", padx=5)
        ttk.Button(frame, text="Nueva cotización", command=self.nueva_cotizacion).pack(side="right", padx=5)

    def _set_quote_number(self) -> None:
        self.var_numero.set(datetime.now().strftime("COT-%Y%m%d-%H%M%S"))

    def agregar_item(self) -> None:
        descripcion = self.var_desc.get().strip()
        if not descripcion:
            messagebox.showwarning("Dato requerido", "Ingresa una descripción.")
            return

        try:
            cantidad = float(self.var_cant.get())
            precio = float(self.var_precio.get())
        except ValueError:
            messagebox.showerror("Formato inválido", "Cantidad y precio deben ser numéricos.")
            return

        if cantidad <= 0 or precio < 0:
            messagebox.showerror("Dato inválido", "Cantidad debe ser mayor a 0 y precio no negativo.")
            return

        item = ItemCotizacion(descripcion=descripcion, cantidad=cantidad, precio_unitario=precio)
        self.items.append(item)
        self.tabla.insert("", "end", values=(
            item.descripcion,
            f"{item.cantidad:.2f}",
            f"{item.precio_unitario:.2f}",
            f"{item.subtotal:.2f}",
        ))

        self.var_desc.set("")
        self.var_cant.set("1")
        self.var_precio.set("0")
        self.recalcular_totales()

    def eliminar_item(self) -> None:
        selected = self.tabla.selection()
        if not selected:
            return

        for iid in selected:
            index = self.tabla.index(iid)
            self.tabla.delete(iid)
            if 0 <= index < len(self.items):
                self.items.pop(index)

        self.recalcular_totales()

    def subtotal(self) -> float:
        return sum(i.subtotal for i in self.items)

    def total(self) -> float:
        try:
            impuesto = float(self.var_impuesto.get())
        except ValueError:
            impuesto = 0
        return self.subtotal() * (1 + impuesto / 100)

    def recalcular_totales(self) -> None:
        self.var_subtotal.set(f"{self.subtotal():.2f}")
        self.var_total.set(f"{self.total():.2f}")

    def obtener_payload(self) -> dict:
        return {
            "numero": self.var_numero.get().strip(),
            "fecha": self.var_fecha.get().strip(),
            "cliente": self.var_cliente.get().strip(),
            "contacto": self.var_contacto.get().strip(),
            "impuesto": self.var_impuesto.get().strip(),
            "subtotal": self.subtotal(),
            "total": self.total(),
            "items": [asdict(item) for item in self.items],
        }

    def guardar_json(self) -> None:
        if not self.items:
            messagebox.showwarning("Sin datos", "Agrega al menos un producto/servicio.")
            return

        payload = self.obtener_payload()
        filename = f"{payload['numero'] or 'cotizacion'}.json"
        output = filedialog.asksaveasfilename(
            title="Guardar cotización",
            initialdir=str(DATA_DIR),
            initialfile=filename,
            defaultextension=".json",
            filetypes=[("Archivos JSON", "*.json")],
        )
        if not output:
            return

        with open(output, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)

        messagebox.showinfo("Guardado", f"Cotización guardada en:\n{output}")

    def cargar_json(self) -> None:
        path = filedialog.askopenfilename(
            title="Cargar cotización",
            initialdir=str(DATA_DIR),
            filetypes=[("Archivos JSON", "*.json")],
        )
        if not path:
            return

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.nueva_cotizacion(reset_quote=False)
        self.var_numero.set(data.get("numero", ""))
        self.var_fecha.set(data.get("fecha", datetime.now().strftime("%Y-%m-%d")))
        self.var_cliente.set(data.get("cliente", ""))
        self.var_contacto.set(data.get("contacto", ""))
        self.var_impuesto.set(str(data.get("impuesto", "16")))

        for item_dict in data.get("items", []):
            item = ItemCotizacion(
                descripcion=item_dict["descripcion"],
                cantidad=float(item_dict["cantidad"]),
                precio_unitario=float(item_dict["precio_unitario"]),
            )
            self.items.append(item)
            self.tabla.insert("", "end", values=(
                item.descripcion,
                f"{item.cantidad:.2f}",
                f"{item.precio_unitario:.2f}",
                f"{item.subtotal:.2f}",
            ))

        self.recalcular_totales()

    def exportar_pdf(self) -> None:
        if not self.items:
            messagebox.showwarning("Sin datos", "Agrega al menos un producto/servicio.")
            return

        payload = self.obtener_payload()
        filename = f"{payload['numero'] or 'cotizacion'}.pdf"
        output = filedialog.asksaveasfilename(
            title="Exportar cotización a PDF",
            initialdir=str(DATA_DIR),
            initialfile=filename,
            defaultextension=".pdf",
            filetypes=[("Archivo PDF", "*.pdf")],
        )

        if not output:
            return

        c = canvas.Canvas(output, pagesize=LETTER)
        width, height = LETTER

        y = height - 50
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, y, "COTIZACIÓN")

        c.setFont("Helvetica", 10)
        y -= 25
        c.drawString(50, y, f"Número: {payload['numero']}")
        c.drawString(300, y, f"Fecha: {payload['fecha']}")

        y -= 18
        c.drawString(50, y, f"Cliente: {payload['cliente']}")
        y -= 18
        c.drawString(50, y, f"Contacto: {payload['contacto']}")

        y -= 30
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y, "Descripción")
        c.drawString(330, y, "Cant.")
        c.drawString(390, y, "P. Unitario")
        c.drawString(490, y, "Subtotal")

        y -= 10
        c.line(50, y, 560, y)

        c.setFont("Helvetica", 10)
        for item in self.items:
            y -= 18
            if y < 90:
                c.showPage()
                y = height - 50
            c.drawString(50, y, item.descripcion[:48])
            c.drawRightString(370, y, f"{item.cantidad:.2f}")
            c.drawRightString(470, y, f"{item.precio_unitario:.2f}")
            c.drawRightString(560, y, f"{item.subtotal:.2f}")

        y -= 30
        c.line(360, y, 560, y)
        y -= 18
        c.drawRightString(470, y, "Subtotal:")
        c.drawRightString(560, y, f"{self.subtotal():.2f}")
        y -= 18
        c.drawRightString(470, y, f"Impuesto ({self.var_impuesto.get()}%):")
        impuesto_valor = self.total() - self.subtotal()
        c.drawRightString(560, y, f"{impuesto_valor:.2f}")
        y -= 18
        c.setFont("Helvetica-Bold", 10)
        c.drawRightString(470, y, "Total:")
        c.drawRightString(560, y, f"{self.total():.2f}")

        c.save()
        messagebox.showinfo("PDF generado", f"Archivo creado en:\n{output}")

    def nueva_cotizacion(self, reset_quote: bool = True) -> None:
        self.var_cliente.set("")
        self.var_contacto.set("")
        self.var_fecha.set(datetime.now().strftime("%Y-%m-%d"))
        self.var_impuesto.set("16")
        self.items.clear()
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        if reset_quote:
            self._set_quote_number()

        self.recalcular_totales()


if __name__ == "__main__":
    root = tk.Tk()
    style = ttk.Style(root)
    if "vista" in style.theme_names():
        style.theme_use("vista")
    app = AppCotizador(root)
    root.mainloop()

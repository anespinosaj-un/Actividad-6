# -*- coding: utf-8 -*-

import os
from dataclasses import dataclass
from datetime import date
from typing import List, Optional
import tkinter as tk
from tkinter import ttk, messagebox

# Archivo de texto en la misma carpeta del programa
ARCHIVO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "contactos.txt")
SEPARADOR = "!"


# -----------------------------
# Modelo de datos
# -----------------------------

@dataclass
class Contacto:
    nombres: str
    apellidos: str
    fecha_nacimiento: str  # formato aaaa-mm-dd
    direccion: str
    telefono: str
    correo: str

    def clave(self) -> str:
        """Identificador del contacto: nombre completo (sin distinguir mayúsculas)."""
        return f"{self.nombres} {self.apellidos}".strip().lower()

    def a_linea(self) -> str:
        """Convierte el contacto en una línea de texto para el archivo."""
        return SEPARADOR.join([self.nombres, self.apellidos, self.fecha_nacimiento,
                               self.direccion, self.telefono, self.correo])

    @staticmethod
    def desde_linea(linea: str) -> Optional["Contacto"]:
        """Crea un contacto a partir de una línea del archivo."""
        partes = linea.rstrip("\n").split(SEPARADOR)
        if len(partes) != 6:
            return None  # línea vacía o dañada
        return Contacto(*partes)

    def a_texto(self) -> str:
        return f"{self.nombres} {self.apellidos} | {self.fecha_nacimiento} | {self.direccion} | {self.telefono} | {self.correo}"


# -----------------------------
# Manejo del archivo de texto (CRUD)
# -----------------------------

class ArchivoContactos:
    def __init__(self, ruta: str = ARCHIVO):
        self.ruta = ruta
        # Si el archivo no existe, se crea vacío
        if not os.path.exists(self.ruta):
            open(self.ruta, "w", encoding="utf-8").close()

    def leer_todos(self) -> List[Contacto]:
        """READ: lee todas las líneas del archivo y las convierte en contactos."""
        contactos = []
        with open(self.ruta, "r", encoding="utf-8") as f:
            for linea in f:
                c = Contacto.desde_linea(linea)
                if c:
                    contactos.append(c)
        return contactos

    def buscar(self, clave: str) -> Optional[Contacto]:
        for c in self.leer_todos():
            if c.clave() == clave.lower():
                return c
        return None

    def crear(self, contacto: Contacto) -> bool:
        """CREATE: agrega el contacto al final del archivo. False si ya existe."""
        if self.buscar(contacto.clave()):
            return False
        with open(self.ruta, "a", encoding="utf-8") as f:
            f.write(contacto.a_linea() + "\n")
        return True

    def _reescribir(self, contactos: List[Contacto]):
        """Reescribe el archivo completo con la lista dada (usa un temporal, como la guía)."""
        temporal = self.ruta + ".tmp"
        with open(temporal, "w", encoding="utf-8") as f:
            for c in contactos:
                f.write(c.a_linea() + "\n")
        os.replace(temporal, self.ruta)

    def actualizar(self, clave_original: str, nuevo: Contacto) -> bool:
        """UPDATE: reemplaza el contacto con la clave dada. False si no existe."""
        contactos = self.leer_todos()
        encontrado = False
        for i, c in enumerate(contactos):
            if c.clave() == clave_original.lower():
                contactos[i] = nuevo
                encontrado = True
                break
        if encontrado:
            self._reescribir(contactos)
        return encontrado

    def eliminar(self, clave: str) -> bool:
        """DELETE: borra el contacto con la clave dada. False si no existe."""
        contactos = self.leer_todos()
        restantes = [c for c in contactos if c.clave() != clave.lower()]
        if len(restantes) == len(contactos):
            return False
        self._reescribir(restantes)
        return True


# -----------------------------
# Interfaz gráfica (tkinter)
# -----------------------------

class VentanaContactoApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Contactos - CRUD con archivo de texto")
        self.root.geometry("820x360")
        self.root.resizable(False, False)

        self.archivo = ArchivoContactos()
        self.contactos_mostrados: List[Contacto] = []
        self.clave_seleccionada: Optional[str] = None

        self._crear_componentes()
        self.leer()  # mostrar los contactos guardados al iniciar

    def _crear_componentes(self):
        form = ttk.LabelFrame(self.root, text="Detalles del contacto")
        form.grid(row=0, column=0, padx=10, pady=10, sticky="n")

        etiquetas = ["Nombres:", "Apellidos:", "Fecha nacimiento (aaaa-mm-dd):",
                     "Dirección:", "Teléfono:", "Correo:"]
        self.entradas: List[ttk.Entry] = []
        for i, texto in enumerate(etiquetas):
            ttk.Label(form, text=texto).grid(row=i, column=0, padx=8, pady=5, sticky="w")
            entrada = ttk.Entry(form, width=30)
            entrada.grid(row=i, column=1, padx=8, pady=5)
            self.entradas.append(entrada)

        (self.entry_nombres, self.entry_apellidos, self.entry_fecha,
         self.entry_direccion, self.entry_telefono, self.entry_correo) = self.entradas

        # Botones CRUD
        botones = ttk.Frame(form)
        botones.grid(row=6, column=0, columnspan=2, pady=(12, 8))
        ttk.Button(botones, text="Create", width=10, command=self.crear).grid(row=0, column=0, padx=4)
        ttk.Button(botones, text="Read", width=10, command=self.leer).grid(row=0, column=1, padx=4)
        ttk.Button(botones, text="Update", width=10, command=self.actualizar).grid(row=0, column=2, padx=4)
        ttk.Button(botones, text="Delete", width=10, command=self.eliminar).grid(row=0, column=3, padx=4)
        ttk.Button(form, text="Limpiar campos", command=self.limpiar_campos).grid(
            row=7, column=0, columnspan=2, sticky="ew", padx=8, pady=(0, 8))

        # Lista de contactos leídos del archivo
        panel = ttk.LabelFrame(self.root, text="Contactos en contactos.txt (clic para seleccionar)")
        panel.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="nsew")
        self.listbox = tk.Listbox(panel, height=16, width=58)
        scroll = ttk.Scrollbar(panel, orient=tk.VERTICAL, command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scroll.set)
        self.listbox.grid(row=0, column=0, padx=(8, 0), pady=8)
        scroll.grid(row=0, column=1, sticky="ns", pady=8, padx=(0, 8))
        self.listbox.bind("<<ListboxSelect>>", self.seleccionar)

    # ---------- utilidades del formulario ----------

    def _leer_formulario(self) -> Optional[Contacto]:
        """Valida los campos y devuelve un Contacto, o None si hay error."""
        valores = [e.get().strip() for e in self.entradas]
        nombres, apellidos, fecha, direccion, telefono, correo = valores

        if "" in (nombres, apellidos, direccion, telefono, correo):
            messagebox.showwarning("Mensaje", "Error en ingreso de datos\nNo se permiten campos vacíos")
            return None
        if any(SEPARADOR in v for v in valores):
            messagebox.showwarning("Mensaje", f"Los campos no pueden contener el carácter '{SEPARADOR}'")
            return None
        if fecha:
            try:
                date.fromisoformat(fecha)
            except ValueError:
                messagebox.showwarning("Mensaje", "Formato de fecha inválido. Use aaaa-mm-dd.")
                return None
        if not telefono.isdigit():
            messagebox.showwarning("Mensaje", "El teléfono solo debe contener números")
            return None
        if "@" not in correo:
            messagebox.showwarning("Mensaje", "El correo no es válido")
            return None
        return Contacto(nombres, apellidos, fecha, direccion, telefono, correo)

    def limpiar_campos(self):
        for e in self.entradas:
            e.delete(0, tk.END)
        self.clave_seleccionada = None
        self.listbox.selection_clear(0, tk.END)

    def seleccionar(self, _evento=None):
        """Carga en el formulario el contacto seleccionado en la lista."""
        sel = self.listbox.curselection()
        if not sel:
            return
        c = self.contactos_mostrados[sel[0]]
        valores = [c.nombres, c.apellidos, c.fecha_nacimiento, c.direccion, c.telefono, c.correo]
        for e, v in zip(self.entradas, valores):
            e.delete(0, tk.END)
            e.insert(0, v)
        self.clave_seleccionada = c.clave()

    # ---------- operaciones CRUD ----------

    def crear(self):
        contacto = self._leer_formulario()
        if not contacto:
            return
        try:
            if self.archivo.crear(contacto):
                messagebox.showinfo("Create", "Contacto agregado al archivo")
                self.limpiar_campos()
                self.leer()
            else:
                messagebox.showwarning("Create", "El contacto ya existe en el archivo")
        except OSError as ex:
            messagebox.showerror("Error", f"No se pudo escribir el archivo:\n{ex}")

    def leer(self):
        try:
            self.contactos_mostrados = self.archivo.leer_todos()
        except OSError as ex:
            messagebox.showerror("Error", f"No se pudo leer el archivo:\n{ex}")
            return
        self.listbox.delete(0, tk.END)
        for c in self.contactos_mostrados:
            self.listbox.insert(tk.END, c.a_texto())
        if not self.contactos_mostrados:
            self.listbox.insert(tk.END, "(El archivo no tiene contactos)")
            self.contactos_mostrados = []

    def actualizar(self):
        if not self.clave_seleccionada:
            messagebox.showwarning("Update", "Seleccione en la lista el contacto que desea actualizar")
            return
        nuevo = self._leer_formulario()
        if not nuevo:
            return
        # Evitar que el nuevo nombre choque con otro contacto existente
        if nuevo.clave() != self.clave_seleccionada and self.archivo.buscar(nuevo.clave()):
            messagebox.showwarning("Update", "Ya existe otro contacto con ese nombre")
            return
        try:
            if self.archivo.actualizar(self.clave_seleccionada, nuevo):
                messagebox.showinfo("Update", "Contacto actualizado")
                self.limpiar_campos()
                self.leer()
            else:
                messagebox.showwarning("Update", "El contacto no existe en el archivo")
        except OSError as ex:
            messagebox.showerror("Error", f"No se pudo actualizar el archivo:\n{ex}")

    def eliminar(self):
        # Se elimina el seleccionado o, si no hay selección, el que coincida con nombres + apellidos
        clave = self.clave_seleccionada or \
            f"{self.entry_nombres.get().strip()} {self.entry_apellidos.get().strip()}".strip().lower()
        if not clave:
            messagebox.showwarning("Delete", "Seleccione un contacto o escriba nombres y apellidos")
            return
        if not messagebox.askyesno("Delete", "¿Desea eliminar este contacto?"):
            return
        try:
            if self.archivo.eliminar(clave):
                messagebox.showinfo("Delete", "Contacto eliminado del archivo")
                self.limpiar_campos()
                self.leer()
            else:
                messagebox.showwarning("Delete", "El contacto no existe en el archivo")
        except OSError as ex:
            messagebox.showerror("Error", f"No se pudo modificar el archivo:\n{ex}")


def main():
    root = tk.Tk()
    VentanaContactoApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

""" ESTE PROGRAMA PERMITE:
    AGREGAR PRODUCTOS A UN INVENTARIO, ELIMINAR PRODUCTOS, MODIFICAR PRODUCTOS Y MOSTRAR EL INVENTARIO COMPLETO.
    VER PRODUCTOS POR CATEGORIA, BUSCAR PRODUCTOS(inventario) POR NOMBRE Y GUARDAR EL INVENTARIO EN UN ARCHIVO DE TEXTO.
    PROYECTO FINAL DEL CURSO DE INTRODUCIN A PYTHON DEL PROGRAMA TALENTO TECH
    ESTUDIANTE ISAAC CONTRERAS DNI 95655208
"""
import sqlite3
import os

# ----------------------------------------------------------------------
#                             CONEXION y CREACION
# ----------------------------------------------------------------------
def conectar_db():
    """
    CONECTA CON SQLITE 
    """
    # Abre (o crea) la base de datos local 'inventario.db' y asegura
    # que la tabla 'productos' exista con la estructura esperada.
    conexion = sqlite3.connect("inventario.db")
    cursor = conexion.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        categoria TEXT NOT NULL,
        precio  REAL NOT NULL
        )
    """)
    conexion.commit()
    return conexion

# --------------------------------------------------------------------
#                              OPERACIONES CRUD
# --------------------------------------------------------------------

def agregar_producto(conexion): 
    """Pide datos al usuario y los guarda en la base de datos."""
    print("\n ---  ✅Nuevo producto✅  ---")
    # --- Validación del nombre ---
    # Se exige nombre no vacío, longitud máxima y se verifica duplicado
    while True:
        nombre = input("     Nombre: ").strip()
        if not nombre:
            print("❌❌❌ El nombre no puede estar vacío ❌❌❌")
            continue
        if len(nombre) > 100:
            print("❌❌❌ El nombre no puede superar 100 caracteres ❌❌❌")
            continue
        cursor = conexion.cursor()
        cursor.execute("SELECT COUNT(*) FROM productos WHERE LOWER(nombre) = LOWER(?)", (nombre,))
        if cursor.fetchone()[0] > 0:
            confirmar = input("⚠️ Ya existe un producto con ese nombre. Deseas continuar? (s/n): ").strip().lower()
            if confirmar not in ("s", "si"):
                print("Operación cancelada — ingresa otro nombre.")
                continue
        break

    # Categoria: no vacío y largo máximo
    # --- Validación de la categoría ---
    # Se normaliza a formato Title (primera letra mayúscula)
    while True:
        categoria = input(" ---  ✅categoria:✅---   ").strip()
        if not categoria:
            print("❌❌❌ La categoria no puede estar vacía ❌❌❌")
            continue
        if len(categoria) > 50:
            print("❌❌❌ La categoria no puede superar 50 caracteres ❌❌❌")
            continue
        categoria = categoria.title()
        break

    # Precio: número válido, mayor que 0 y con un tope razonable
    # --- Validación del precio ---
    # Acepta comas o puntos como separador decimal y obliga valor positivo
    while True:
        try:
            precio_input = input(" ---  ✅Precio: $---  ✅  ").replace(",", ".").strip()
            precio = float(precio_input)
            if precio <= 0:
                print(" ❌❌❌ El precio debe ser mayor a 0 ❌❌❌")
                continue
            if precio > 1_000_000:
                print(" ❌❌❌ El precio parece demasiado alto. Verifica el valor. ❌❌❌")
                continue
            break
        except ValueError:
            print(" ❌❌❌ Ingresa un numero valido (ej: 1200.40) ❌❌❌")
    cursor = conexion.cursor()
    try:
        cursor.execute("INSERT INTO productos (nombre,categoria,precio) VALUES (?,?,?) ",(nombre,categoria,precio))
        conexion.commit()
        print(f" ✅ Producto ✅ '{nombre}' la categoria '{categoria}' y el precio '${precio:,.2f}' han sido agregados correctamente.")
    except sqlite3.Error as e:
        conexion.rollback()
        print(f"\n ❌❌❌ ERROR AL GUARDAR DATO: '{e}' ❌❌❌")

def ver_productos(conexion):
    """MUESTRA LOS PRODUCTOS COMO TABLAS"""
    cursor = conexion.cursor()
    # Recupera todos los productos ordenados por su ID
    cursor.execute("SELECT id, nombre, categoria, precio FROM productos ORDER BY id")
    filas = cursor.fetchall()

    if not filas:
        print("\n ❌❌❌NO HAY PRODUCTOS CARGADOS❌❌❌")
        return

    print("\n" + "-" * 60)
    print(f"  {'ID':<5} {'NOMBRE':<20} {'CATEGORÍA':<15} {'PRECIO':>15}")
    print("-" * 60)
    for id_, nombre, categoria, precio in filas:
        print(f"  {id_:<5} {nombre:<20} {categoria:<15} ${precio:>14,.2f}")
    print("-" * 60)
    print(f"  Total de productos: {len(filas)}")
    
def buscar_productos(conexion):
    """ BUSCAR PRODUCTOS POR NOMBRE"""
    termino = input("\n Ingresa el nombre a buscar: ").strip()
    if not termino or len(termino) < 2:
        print(" ❌❌❌ CORREGIR: El termino de busqueda debe tener al menos 2 caracteres ❌❌❌")
        return

    cursor = conexion.cursor()
    # Usa LIKE para búsquedas parciales (insensible a mayúsculas según DB)
    cursor.execute("SELECT id,nombre,categoria,precio FROM productos WHERE nombre LIKE ? ORDER BY id", (f"%{termino}%",) )
    filas = cursor.fetchall()

    if not filas:
        print(f" ❌❌❌ No se encontraron los productos con este '{termino}' ❌❌❌")
        return

    print(f"\n  Se encontraron {len(filas)} resultado(s):")
    for id_, nombre, categoria, precio in filas:
        print(f"    ID: {id_} | {nombre} | {categoria} | ${precio:,.2f}")
    
def eliminar_productos(conexion):
    """ELIMINA PRODUCTOS POR SU ID"""
    ver_productos(conexion)

    try:
        id_eliminar = int(input("\n Ingresa el ID del producto a eliminar: ").strip()) # 1
        if id_eliminar <= 0:
            print(" ❌❌❌ el id debe ser un numero entero positivo ❌❌❌")
            return
    except ValueError:
        print(" ❌❌❌ el id debe ser un numero entero ❌❌❌")
        return

    cursor = conexion.cursor()
    cursor.execute("SELECT nombre FROM productos WHERE id = ? " , (id_eliminar,)) # id=1 nombre="algo" cat="algo mas" precio=1231 -> ["1","coca-cola","categora",1231432]
    fila = cursor.fetchone()

    if not fila:
        print(f" ❌❌❌ No existe ningun producto con el id '{id_eliminar}' ❌❌❌")
        return

    nombre = fila[0]
    print(f"\n Producto encontrado: {nombre}")
    # Se solicita confirmación antes de eliminar definitivamente
    respuesta = input(f" ¿ Confirmas que queres eliminar '{nombre}' teclea (s/n): ").strip().lower()

    if respuesta not in ("s", "si"):
        print("❌❌❌ Operacion cancelada ❌❌❌")
        return

    try:
        cursor.execute("DELETE FROM productos WHERE id = ?",(id_eliminar,))
        conexion.commit()
        print(f"✅ producto '{nombre}' SE ELIMINO CORRECTAMENTE... ✅")
    except sqlite3.Error as e:
        conexion.rollback()
        print(f"\n ❌❌❌ Error al eliminar: '{e}' ❌❌❌")

# ----------------------------------------------------------------------
#                                MENU PRINCIPAL
# ----------------------------------------------------------------------

def limpiar_pantalla():
    # Limpia la consola (compatible Windows/Unix)
    os.system("cls" if os.name == "nt" else "clear")

def pausar():
    # Pausa hasta que el usuario presione ENTER
    input("\n Presioná ENTER para continuar...")

def main():
    conexion = conectar_db()

    while True:
        limpiar_pantalla()
        print("   ✅✅✅✅                  SISTEMA DE GESTIÓN DE PRODUCTOS                    ✅✅✅✅")
        print("✅" * 50)
        print("                                  1) ➕  Agregar producto")
        print("                                  2) 📋  Ver todos los productos")
        print("                                  3) 🔎  Buscar producto")
        print("                                  4) 🗑️  Eliminar producto")
        print("                                  5) 🚪  Salir")
        print("✅" * 50)

        # Entrada del usuario para decidir la acción a ejecutar
        opcion = input("             Selecciona una opcion (1-5): ").strip()

        if opcion == "1":                 
            agregar_producto(conexion)
            pausar()
        elif opcion == "2":
            ver_productos(conexion)
            pausar()
        elif opcion == "3":
            buscar_productos(conexion)
            pausar()
        elif opcion == "4":
            eliminar_productos(conexion)
            pausar()
        elif opcion == "5":
            print("\n Hasta luego")
            break
        else:
            print(" Opcion invalida. Igresa un numero del 1 al 5...")
            pausar()


    conexion.close()

if __name__ == "__main__":
        main()



    
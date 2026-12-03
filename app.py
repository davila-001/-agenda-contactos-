from flask import Flask, render_template_string, request, redirect
import sqlite3

app = Flask(__name__)

# Función para conectar a la base de datos
def get_db():
    conexion = sqlite3.connect('agenda.db')
    conexion.row_factory = sqlite3.Row
    return conexion

# Crear la tabla si no existe
def init_db():
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contactos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            telefono TEXT NOT NULL,
            correo TEXT NOT NULL
        )
    ''')
    db.commit()
    db.close()

init_db()

# Página principal - Leer todos los contactos
@app.route('/')
def index():
    db = get_db()
    contactos = db.execute('SELECT * FROM contactos').fetchall()
    db.close()
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Agenda de Contactos</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 30px auto;
            padding: 20px;
            background-color: #f0f8ff;
        }
        h1 {
            text-align: center;
            color: #4a6fa5;
        }
        .formulario, .lista {
            background: white;
            padding: 20px;
            margin-bottom: 20px;
            border-radius: 12px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        input {
            width: 100%;
            padding: 8px;
            margin: 5px 0 15px;
            border: 2px solid #a8d8ea;
            border-radius: 6px;
            box-sizing: border-box;
        }
        button {
            background-color: #4a6fa5;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 16px;
        }
        button:hover {
            background-color: #365f8c;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 10px;
        }
        th, td {
            padding: 10px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }
        th {
            background-color: #a8d8ea;
        }
        .btn-eliminar {
            background-color: #e74c3c;
            padding: 5px 10px;
            font-size: 14px;
        }
        .btn-eliminar:hover {
            background-color: #c0392b;
        }
        .btn-editar {
            background-color: #f39c12;
            padding: 5px 10px;
            font-size: 14px;
            margin-right: 5px;
        }
        .btn-editar:hover {
            background-color: #d68910;
        }
    </style>
</head>
<body>
    <h1>📒 Agenda de Contactos</h1>

    <!-- Formulario para agregar contacto -->
    <div class="formulario">
        <h3>Agregar Nuevo Contacto</h3>
        <form method="POST" action="/agregar">
            <label>Nombre:</label>
            <input type="text" name="nombre" required>
            
            <label>Teléfono:</label>
            <input type="text" name="telefono" required>
            
            <label>Correo:</label>
            <input type="email" name="correo" required>
            
            <button type="submit">➕ Agregar Contacto</button>
        </form>
    </div>

    <!-- Lista de contactos -->
    <div class="lista">
        <h3>Lista de Contactos</h3>
        <table>
            <tr>
                <th>Nombre</th>
                <th>Teléfono</th>
                <th>Correo</th>
                <th>Acciones</th>
            </tr>
            {% for contacto in contactos %}
            <tr>
                <td>{{ contacto.nombre }}</td>
                <td>{{ contacto.telefono }}</td>
                <td>{{ contacto.correo }}</td>
                <td>
                    <a href="/editar/{{ contacto.id }}" class="btn-editar">✏️ Editar</a>
                    <a href="/eliminar/{{ contacto.id }}" class="btn-eliminar" onclick="return confirm('¿Eliminar este contacto?')">🗑️ Eliminar</a>
                </td>
            </tr>
            {% else %}
            <tr>
                <td colspan="4" style="text-align:center; color:#888;">No hay contactos registrados aún 😊</td>
            </tr>
            {% endfor %}
        </table>
    </div>
</body>
</html>
    ''', contactos=contactos)

# Crear - Agregar contacto
@app.route('/agregar', methods=['POST'])
def agregar():
    nombre = request.form['nombre']
    telefono = request.form['telefono']
    correo = request.form['correo']
    
    db = get_db()
    db.execute('INSERT INTO contactos (nombre, telefono, correo) VALUES (?, ?, ?)',
               (nombre, telefono, correo))
    db.commit()
    db.close()
    return redirect('/')

# Editar - Mostrar formulario de edición
@app.route('/editar/<int:id>')
def editar(id):
    db = get_db()
    contacto = db.execute('SELECT * FROM contactos WHERE id = ?', (id,)).fetchone()
    db.close()
    
    return render_template_string('''
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <title>Editar Contacto</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 600px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f0f8ff;
        }
        h2 {
            text-align: center;
            color: #4a6fa5;
        }
        .formulario {
            background: white;
            padding: 25px;
            border-radius: 12px;
            box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        }
        input {
            width: 100%;
            padding: 8px;
            margin: 5px 0 15px;
            border: 2px solid #a8d8ea;
            border-radius: 6px;
            box-sizing: border-box;
        }
        button {
            background-color: #f39c12;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 16px;
        }
        a {
            display: inline-block;
            margin-top: 15px;
            color: #4a6fa5;
            text-decoration: none;
        }
    </style>
</head>
<body>
    <div class="formulario">
        <h2>✏️ Editar Contacto</h2>
        <form method="POST" action="/actualizar/{{ contacto.id }}">
            <label>Nombre:</label>
            <input type="text" name="nombre" value="{{ contacto.nombre }}" required>
            
            <label>Teléfono:</label>
            <input type="text" name="telefono" value="{{ contacto.telefono }}" required>
            
            <label>Correo:</label>
            <input type="email" name="correo" value="{{ contacto.correo }}" required>
            
            <button type="submit">💾 Guardar Cambios</button>
        </form>
        <a href="/">← Volver a la lista</a>
    </div>
</body>
</html>
    ''', contacto=contacto)

# Actualizar - Guardar cambios
@app.route('/actualizar/<int:id>', methods=['POST'])
def actualizar(id):
    nombre = request.form['nombre']
    telefono = request.form['telefono']
    correo = request.form['correo']
    
    db = get_db()
    db.execute('UPDATE contactos SET nombre = ?, telefono = ?, correo = ? WHERE id = ?',
               (nombre, telefono, correo, id))
    db.commit()
    db.close()
    return redirect('/')

# Eliminar - Borrar contacto
@app.route('/eliminar/<int:id>')
def eliminar(id):
    db = get_db()
    db.execute('DELETE FROM contactos WHERE id = ?', (id,))
    db.commit()
    db.close()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)

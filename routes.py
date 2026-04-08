from flask import Flask, render_template, request, redirect, url_for, flash 
import database
import models
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'Jahm7981'

# --- CONFIGURACIÓN DE CARPETAS ---
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# --- RUTAS ---

@app.route('/')
def index():
    dogs_data = database.get_available_dogs()
    available_dogs = [
        models.Dog(row[0], row[1], row[2], row[3], row[4]) 
        for row in dogs_data
    ]
    return render_template('catalogo.html', dogs=available_dogs)

@app.route('/registrar')
def vista_formulario():
    return render_template('registrarperros.html')

@app.route('/adoptar/<int:dog_id>')
def form_adopcion(dog_id):
    dog = database.get_dog_by_id(dog_id)
    if not dog:
        return "Perrito no encontrado", 404
    dog_obj = models.Dog(dog[0], dog[1], dog[2], dog[3], dog[4])
    return render_template('confirmacion.html', dog=dog_obj)

@app.route('/confirmar_adopcion', methods=['POST'])
def procesar_adopcion():
    dog_id = request.form['dog_id']
    name = request.form['name']
    lastname = request.form['lastname']
    address = request.form['address']
    id_card = request.form['id_card']
    
    success = database.register_adoption_transactional(dog_id, name, lastname, address, id_card)

    if success:
        flash("¡Felicidades! Adopción exitosa.", "success")
        return redirect(url_for('index'))
    else:
        flash("Error al procesar la adopción.", "error")
        return redirect(url_for('index'))

@app.route('/agregar-perro', methods=['POST'])
def agregar_perro():
    nombre = request.form.get('nombre')
    edad = request.form.get('edad')
    raza = request.form.get('raza')
    foto = request.files.get('foto')

    if foto and foto.filename != '':
        filename = secure_filename(foto.filename)
        foto.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        
        success = database.add_new_dog(nombre, edad, raza, filename)
        
        if success:
            flash("¡Perrito nuevo agregado exitosamente!", "success")
            return redirect(url_for('vista_formulario'))
            
    flash("Error al agregar perro o no se subió foto", "error")
    return redirect(url_for('vista_formulario'))


@app.route('/historial')
def historial():
    try:
        datos_historial = database.get_adoption_history()
        
        return render_template('historial.html', adopciones=datos_historial)
    except Exception as e:
        print(f"Error al cargar el historial: {e}")
        flash("No se pudo cargar el historial de adopciones.", "error")
        return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
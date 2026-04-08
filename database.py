import config
from datetime import datetime

def get_available_dogs():
    conn = config.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, age, breed, image FROM Dog WHERE adopted = FALSE")
    dogs_data = cur.fetchall()
    conn.close()
    return dogs_data

def get_dog_by_id(dog_id):
    conn = config.get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name, age, breed, image FROM Dog WHERE id = %s", (dog_id,))
    dog_data = cur.fetchone()
    conn.close()
    return dog_data

def register_adoption_transactional(dog_id, adopter_name, adopter_lastname, address, id_card):
    conn = config.get_db_connection()
    if not conn: return False
    
    cur = conn.cursor()
    try:
        conn.autocommit = False
        
        # 1. Verificar si la persona ya existe por su id_card
        cur.execute("SELECT id FROM Person WHERE id_card = %s", (id_card,))
        person = cur.fetchone()
        
        if person:
            person_id = person[0]
        else:
            # Si no existe, la creamos
            sql_person = "INSERT INTO Person (name, lastName, id_card) VALUES (%s, %s, %s)"
            cur.execute(sql_person, (adopter_name, adopter_lastname, id_card))
            person_id = cur.lastrowid
        
        # 2. Registrar en la tabla Adopter (si no existe ya para esta persona)
        cur.execute("SELECT person_id FROM Adopter WHERE person_id = %s", (person_id,))
        if not cur.fetchone():
            sql_adopter = "INSERT INTO Adopter (person_id, address) VALUES (%s, %s)"
            cur.execute(sql_adopter, (person_id, address))

        # 3. Guardar el registro en la tabla intermedia Adoption
        fecha_actual = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        sql_adoption = "INSERT INTO Adoption (dog_id, adopter_id, adoption_date) VALUES (%s, %s, %s)"
        cur.execute(sql_adoption, (dog_id, person_id, fecha_actual))
        
        # 4. Actualizar el perro a adoptado
        sql_dog = "UPDATE Dog SET adopted = TRUE WHERE id = %s"
        cur.execute(sql_dog, (dog_id,))
        
        conn.commit()
        return True
        
    except Exception as e:
        print(f"Error en la transacción de adopción: {e}")
        conn.rollback()
        return False
    finally:
        conn.close()

def add_new_dog(name, age, breed, image_filename):
    conn = config.get_db_connection() 
    cursor = conn.cursor()
    try:
        sql = "INSERT INTO Dog (name, age, breed, adopted, image) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(sql, (name, age, breed, 0, image_filename))
        conn.commit()
        return True
    except Exception as e:
        print(f"Error al registrar perro: {e}")
        return False
    finally:
        cursor.close()
        conn.close()

def get_adoption_history():
    conn = config.get_db_connection()
    cur = conn.cursor(dictionary=True)
    query = """
        SELECT 
            a.id AS folio,
            p.name AS nombre_persona,
            p.lastName AS apellido_persona,
            d.name AS nombre_perro,
            d.breed AS raza,
            a.adoption_date AS fecha
        FROM Adoption a
        INNER JOIN Adopter ad ON a.adopter_id = ad.person_id
        INNER JOIN Person p ON ad.person_id = p.id
        INNER JOIN Dog d ON a.dog_id = d.id
        ORDER BY a.adoption_date DESC
    """
    cur.execute(query)
    historial = cur.fetchall()
    conn.close()
    return historial
import mysql.connector
import bcrypt
import re
print("mysql-connector chargé avec succès ✅")
# Establish a connection
connection = mysql.connector.connect(
    host="localhost",
    user="root",  # Replace with your MySQL username
    password="",  # Replace with your MySQL password
    database="gestion_ticket",
    charset="utf8mb4",
    use_unicode=True,
    autocommit=True
)

# Check if the connection is successful
if connection.is_connected():
    print("Connected to MySQL database")

data_user = {}
id_utilisateur_actuel = 0
regex_email = r"^[\w\.-]+@[\w\.-]+\.\w+$"
regex_mdp = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,}$"


def email_existe(cursor,email):
    cursor.execute(
        "SELECT 1 FROM utilisateurs WHERE email = %s",
        (email,)
    )
    return cursor.fetchone() is not None
def est_admin():
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT role FROM utilisateurs WHERE id_utilisateur = %s", (id_utilisateur_actuel,))
    result = cursor.fetchone()
    
    print(f"[DEBUG] Résultat BD: {result}")
    
    cursor.close()
    
    if result and result['role'].strip() == 'ADMIN':  # ← Ajoute .strip()
        return True
    return False

def connexion():
    global data_user
    global id_utilisateur_actuel

    cursor = connection.cursor(dictionary=True)
    print("=== CONNEXION ===")

    while True:
        while True:
            email = input("Email : ").strip()
            if re.match(regex_email, email):
                if email_existe(cursor,email):
                    break
                else:
                    print("email n'existe pas")                
            else:
                print("Email invalide. Réessaie.")

        mdp = input("Mot de passe : ").strip()
        # récupérer le hash depuis la base
        try:

            cursor.execute(
                "SELECT id_utilisateur, nom, prenom, role, mot_de_passe FROM utilisateurs WHERE email = %s",
                (email,)
            )
        except Exception as e:
            print(e)
        data = cursor.fetchone()

        if data and bcrypt.checkpw(mdp.encode('utf-8'), data['mot_de_passe'].encode('utf-8')):
            data_user = data
            id_utilisateur_actuel = data["id_utilisateur"]
            
            print(f"Bienvenue {data['role']} ")
            
            if data["role"] == "ADMIN":
                menu_admin()
            elif data["role"] == "UTILISATEUR":
                menu_utilisateur()
            break
        else:
            print("Identifiants invalides ")

def inscription():
    cursor = connection.cursor(dictionary=True)
    while True:
            nom = input("Saisir le nom  :")
            if not nom:
                print(" Le nom ne peut pas être vide.")
            if not re.match(r'^[A-Za-zÀ-ÿ ]+$', nom):
                print(" Nom invalide : utilisez uniquement des lettres et espaces.")
            else:
                break
    while True:
            prenom = input("Saisir le prenom  :")
            if not prenom:
                print(" Le prenom  ne peut pas être vide.")
            if not re.match(r'^[A-Za-zÀ-ÿ ]+$', prenom):
                print(" prenom invalide : utilisez uniquement des lettres et espaces.")
            else:
                break
    while True:
            email = input("Email : ").strip()

            if re.match(regex_email, email):
                break
            else:
                print("Email invalide. Réessaie.")
    while True:
        mot_de_passe = input("Mot de passe : ").strip()
        if re.match(regex_mdp, mot_de_passe):
            break
        else:
            print("Mot de passe invalide.")
            print("Il doit contenir au moins 8 caractères, une majuscule, une minuscule et un chiffre.")
    
    mdp_bytes = mot_de_passe.encode('utf-8')
    hash_mdp = bcrypt.hashpw(mdp_bytes, bcrypt.gensalt())
    role = "UTILISATEUR" 
    ajout_inscription = """
    INSERT INTO utilisateurs (nom,prenom,email, mot_de_passe,role) VALUES
        (%s,%s,%s,%s,%s);
    """

    try :
        cursor.execute(ajout_inscription, (nom,prenom,email,hash_mdp.decode('utf-8'),role))
        connection.commit()
        connexion()
    except Exception as e:
        print(e)

def menu_authentification():
    print("================= MENU AUTHENTIFICATION ======================")
    

    while True:
        print('')
        print("1 - Se connecter")
        print("2 - S'inscrire")
        print("3 - Quitter")
        print('')

        choix = input("Veuillez choisir une des options (1-3) : ").strip()

        if choix == "1":
            connexion()

        elif choix == '2':
            inscription()
        elif choix == '3':
            exit()
        else:
            print("Choix invalide. Veuillez entrer 1, 2 ou 3.")

def choisir_priorite():
    while True:
        print("Choisir la priorité du ticket :")
        print("1 - BASSE")
        print("2 - MOYENNE")
        print("3 - HAUTE")
        print("")

        choix = input("Taper un choix (1-3) : ").replace(" ", "")
        
        if choix == "1":
            return "BASSE"
        elif choix == "2":
            return "MOYENNE"
        elif choix == "3":
            return "HAUTE"
        else:
            print("Choix invalide. Réessayez.\n")

def afficher_ticket():

    
    cursor = connection.cursor(dictionary=True)
    query = """
    SELECT 
        t.id_ticket,
        t.titre,
        t.description,
        t.statut,
        t.priorite,
        u.nom
    FROM tickets t
    JOIN utilisateurs u ON t.id_utilisateur = u.id_utilisateur
    
    ORDER BY t.id_ticket;
    """
    cursor.execute(query)
    tickets = cursor.fetchall()

    if not tickets:
        print(" Aucun ticket trouvé.")
        return

    # En-tête
    print("=== LISTE DES TICKETS ===")
    print("-"*100)
    print(f"{'ID':<4} {'TICKET':<20} {'DESCRIPTION':<40} {'STATUT':<10} {'PRIORITE':<8} {'NOM':<10}")
    print("-"*100)

    # Affichage des tickets
    for t in tickets:
        print(
            f"{t['id_ticket']:<4} "
            f"{t['titre'][:20]:<20} "       
            f"{t['description'][:40]:<40} " 
            f"{t['statut']:<10} "
            f"{t['priorite']:<8} "
            f"{t['nom'][:10]:<10}"          
        )

def afficher_mes_ticket():
    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT 
            t.id_ticket,
            t.titre,
            t.description,
            t.statut,
            t.priorite,
            t.id_utilisateur,
            t.date_creation
        FROM tickets t
        WHERE t.id_utilisateur = %s
        ORDER BY t.id_ticket
    """

    cursor.execute(query, (id_utilisateur_actuel,))
    ticket = cursor.fetchall()

    if not ticket:
        print("\nAucun ticket.")
        return None

    print("\n=== LISTE DE MES TICKET ===")
    print("-" * 70)
    print(f"{'ID':<5} {'TICKET':<20} {'DESCRIPTION':<20} {'STATUT':<8} {'PRIORITER':<8}")
    print("-" * 70)

    for p in ticket:
        print(f"{p['id_ticket']:<5} {p['titre']:<20} {p['description']:<20} {p['statut']:<8} {p['priorite']:<8}")
def mon_ticket_existe(cursor, id_ticket,id_utilisateur_actuel):
    cursor.execute(
        "SELECT 1 FROM tickets WHERE id_ticket = %s AND id_utilisateur = %s AND statut = 'En attente'",
        (id_ticket,id_utilisateur_actuel)
    )
    return cursor.fetchone() is not None
def modifie_ticket():
    print("================= MODIFICATION ======================")
    cursor = connection.cursor(dictionary=True)
    
    afficher_mes_ticket()
    
    # Choix du ticket
    while True:
        try:
            id_ticket = int(input("Saisir le numéro du ticket : "))
            if mon_ticket_existe(cursor, id_ticket, id_utilisateur_actuel):
                print("Ticket modifiable ")
                break
            else:
                print("Ticket non modifiable.")
                return
        except ValueError:
            print("Veuillez entrer un nombre valide.")

   
    while True:
        print("\n--- MODIFICATION TICKET ---")
        print("1. Modifier le titre")
        print("2. Modifier la description")
        print("3. Modifier le niveau d'urgence (priorité)")
        print("0. Retour")
        choix = input("Choix : ").strip()

        # Modifier le titre
        if choix == "1":
            while True:
                nouveau_titre = input("Nouveau titre : ").strip()
                if not nouveau_titre:
                    print("Le titre ne peut pas être vide.")
                elif not re.match(r'^[A-Za-zÀ-ÿ ]+$', nouveau_titre):
                    print("Titre invalide : utilisez uniquement des lettres et espaces.")
                else:
                    break
            cursor.execute(
                "UPDATE tickets SET titre = %s WHERE id_ticket = %s AND id_utilisateur = %s",
                (nouveau_titre, id_ticket, id_utilisateur_actuel)
            )
            connection.commit()
            print("Titre modifié avec succès !")

        # Modifier la description
        elif choix == "2":
            while True:
                nouvelle_description = input("Nouvelle description : ").strip()
                if not nouvelle_description:
                    print("La description ne peut pas être vide.")
                elif len(nouvelle_description) < 5:
                    print("La description est trop courte (minimum 5 caractères).")
                else:
                    break
            cursor.execute(
                "UPDATE tickets SET description = %s WHERE id_ticket = %s AND id_utilisateur = %s",
                (nouvelle_description, id_ticket, id_utilisateur_actuel)
            )
            connection.commit()
            print("Description modifiée avec succès !")

        
        elif choix == "3":
            nouvelle_priorite = choisir_priorite()  
            cursor.execute(
                "UPDATE tickets SET priorite = %s WHERE id_ticket = %s AND id_utilisateur = %s",
                (nouvelle_priorite, id_ticket, id_utilisateur_actuel)
            )
            connection.commit()
            print("Priorité modifiée avec succès !")

        # Retour
        elif choix == "0":
            break

        else:
            print(" Choix invalide. Réessayez.")
def supprimer_ticket():
    print("================= SUPPRESSION ======================")
    cursor = connection.cursor(dictionary=True)
    
    afficher_mes_ticket()
    
    while True:
        try:
            id_ticket = int(input("Saisir le numéro du ticket à supprimer : ").strip())
            if mon_ticket_existe(cursor, id_ticket, id_utilisateur_actuel):
                break
            else:
                print("Ticket  non supprimable.")
                return 
        except ValueError:
            print("Veuillez entrer un nombre valide.")

    
    confirm = input(f"Confirmer la suppression du ticket {id_ticket} ? (O/N) : ").strip().upper()
    if confirm == "O":
        cursor.execute(
            "DELETE FROM tickets WHERE id_ticket = %s AND id_utilisateur = %s",
            (id_ticket, id_utilisateur_actuel)
        )
        connection.commit()
        if cursor.rowcount > 0:
            print("Ticket supprimé avec succès !")
        else:
            print("La suppression a échoué.")
    else:
        print("Suppression annulée.")
def ajout_ticket():
    print("================= AJOUT ======================")
    cursor = connection.cursor(dictionary=True)
    while True:
            titre = input("Saisir le ticket  :")
            if not titre:
                print(" Le titre ne peut pas être vide.")
            elif not re.match(r'^[A-Za-zÀ-ÿ ]+$', titre):
                print(" Titre invalide : utilisez uniquement des lettres et espaces.")
            else:
                break
    while True:
        description = input("Saisir la description : ").strip()
        if not description:
            print("La description ne peut pas être vide.")
        elif len(description) < 5:
            print("La description est trop courte (minimum 5 caractères).")
        else:
            break
    priorite = choisir_priorite()
    ajout_ticket = """
    INSERT INTO tickets (titre,description,priorite,id_utilisateur) VALUES
        (%s,%s,%s,%s);
    """
    try: 
        cursor.execute(ajout_ticket,(titre,description,priorite,id_utilisateur_actuel))
        connection.commit()
    except Exception as e :
        print(e)

def menu_utilisateur():
    print("================= MENU PRINCIPAL USER ======================")
    while True:
        print ('')
        print("1. Pour afficher mes tickets  :")
        print("2. Pour ajouter un ticket :")
        print("3. Modifier un ticket :")
        print("4. supprimer un ticket :")
        print("0. Deconnexion :")
        print("9. Pour Quitter :")
        
        
        choix=input('Taper un choix : ').replace(" ", "")
        print('')
        if choix =='1' :
           afficher_mes_ticket()
        elif choix =='2':
            ajout_ticket()
        elif choix =='3':
            modifie_ticket()
        elif choix =='4':
            supprimer_ticket()
        elif choix =='5':
            print
        elif choix=="9":
            exit()
        elif choix =='0' :
            menu_authentification()
        else:
            print('Choix invalide')

def menu_admin ():
    print("================= MENU PRINCIPAL ADMIN ======================")
    while True:
        print ('')
        if not est_admin():
            print("\nACCES NON AUTORISE - Rôle modifié")
            menu_authentification()
            return
        print("1. Pour afficher les tickets  :")
        print("0. Deconnexion :")
        print("9. Pour Quitter :")
        
        choix=input('Taper un choix : ').replace(" ", "")
        print('')
        if choix =='1' :
           if not est_admin():
                print("ACCES NON AUTORISE - Rôle modifié")
                menu_authentification()
                return
           else:
            afficher_ticket()
        elif choix=="9":
            exit()
        elif choix =='0' :
            menu_authentification()
        else:
            print('Choix invalide')

menu_authentification()
connection.close()
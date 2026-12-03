import streamlit as st
import json
from datetime import datetime
from pathlib import Path


st.set_page_config(page_title="Gestionnaire de prospection", layout="wide")

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_FILE = PROJECT_ROOT / "data" / "candidatures.json"
LEGACY_DATA_FILE = Path(__file__).resolve().parents[1] / "data" / "candidatures.json"
FILES_FOLDER = PROJECT_ROOT / "data" / "files"

STATUSES = ["en attente", "acceptée", "rejetée"]
STATUS_COLORS = {
    "en attente": "#f59e0b",
    "acceptée": "#16a34a",
    "rejetée": "#dc2626",
}


def normalize_status(status):
    """Convertit les anciens libellés vers les quatre statuts officiels."""
    return {
        "en cours": "en attente",
        "accepté": "acceptée",
        "rejeté": "rejetée",
        "entretient planifié": "en attente",
        "entretien planifié": "en attente",
    }.get(status, status if status in STATUSES else "en attente")


def display_status(status):
    """Affiche un statut sous forme de badge coloré."""
    label = normalize_status(status)
    color = STATUS_COLORS[label]
    st.markdown(
        f'<span style="background:{color};color:white;padding:4px 10px;'
        f'border-radius:12px;font-weight:600;">{label}</span>',
        unsafe_allow_html=True,
    )


def ensure_files_folder():
    FILES_FOLDER.mkdir(parents=True, exist_ok=True)


def save_uploaded_file(uploaded_file, folder: Path, filename: str) -> str:
    """Enregistre un fichier uploadé et renvoie le nom stocké."""
    target = folder / filename
    with open(target, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return filename


def load():
    """Charge les candidatures depuis le fichier JSON."""
    # Les anciennes versions écrivaient dans src/data. On le garde comme
    # solution de repli afin de ne pas perdre les candidatures existantes.
    source = DATA_FILE if DATA_FILE.exists() and DATA_FILE.stat().st_size > 2 else LEGACY_DATA_FILE
    if source.exists():
        try:
            data = json.loads(source.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except json.JSONDecodeError:
            return []
    return []


def save(data):
    """Sauvegarde les candidatures dans le fichier JSON."""
    ensure_files_folder()
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    # Maintenir l'ancien emplacement synchronisé pendant la migration afin
    # qu'une ancienne installation ne réapparaisse pas après une suppression.
    if LEGACY_DATA_FILE != DATA_FILE and LEGACY_DATA_FILE.exists():
        LEGACY_DATA_FILE.write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )


def update_candidature(candidature_id, **changes):
    """Met à jour une candidature et confirme que la modification a été écrite."""
    data = load()
    for candidature in data:
        if str(candidature.get("id")) == str(candidature_id):
            candidature.update(changes)
            save(data)
            return True
    return False


def next_candidature_id(candidatures):
    """Retourne un identifiant numérique unique, même après une suppression."""
    ids = []
    for candidature in candidatures:
        try:
            ids.append(int(candidature.get("id", 0)))
        except (TypeError, ValueError):
            continue
    return str(max(ids, default=0) + 1)


# ---------- Modèle Candidature ----------


class Cand:
    def __init__(
        self,
        id_,
        entreprise,
        poste,
        date,
        statut="en cours",
        notes="",
        cv_path="",
        lettre_path="",
        lien="",
        entretien=None,
        relance=None,
        relance_effectuee=False,
        relance_date=None,
        modèle_email="standard",
    ):
        self.id = id_
        self.entreprise = entreprise
        self.poste = poste
        self.date = date
        self.statut = statut
        self.notes = notes
        self.cv_path = cv_path
        self.lettre_path = lettre_path
        self.lien = lien
        self.entretien = entretien
        self.relance = relance
        self.relance_effectuee = relance_effectuee
        self.relance_date = relance_date
        self.modèle_email = modèle_email

    def dict(self):
        return {
            "id": self.id,
            "entreprise": self.entreprise,
            "poste": self.poste,
            "date": self.date.isoformat(),
            "statut": self.statut,
            "notes": self.notes,
            "cv_path": self.cv_path,
            "lettre_path": self.lettre_path,
            "lien": self.lien,
            "entretien": self.entretien.isoformat() if self.entretien else None,
            "relance": self.relance.isoformat() if self.relance else None,
            "relance_effectuee": self.relance_effectuee,
            "relance_date": (
                self.relance_date.isoformat() if self.relance_date else None
            ),
            "modèle_email": self.modèle_email,
        }

    @staticmethod
    def from_dict(d):
        relance_date = None
        if d.get("relance_date"):
            relance_date = datetime.fromisoformat(d["relance_date"])
        return Cand(
            id_=d["id"],
            entreprise=d["entreprise"],
            poste=d["poste"],
            date=datetime.fromisoformat(d["date"]),
            statut=d.get("statut", "en cours"),
            notes=d.get("notes", ""),
            cv_path=d.get("cv_path", ""),
            lettre_path=d.get("lettre_path", ""),
            lien=d.get("lien", ""),
            entretien=datetime.fromisoformat(d["entretien"]) if d.get("entretien") else None,
            relance=datetime.fromisoformat(d["relance"]) if d.get("relance") else None,
            relance_effectuee=d.get("relance_effectuee", False),
            relance_date=relance_date,
            modèle_email=d.get("modèle_email", "standard"),
        )


# ---------- Fonctions des Pages ----------


def page_dashboard():
    """Tableau de bord informatif avec catégories séparées."""
    st.title("📊 Tableau de bord")
    cand = load()
    total = len(cand)
    
    st.metric("📝 Total Candidatures", total)
    
    st.divider()
    
    # === SECTION 1: STATUTS DES CANDIDATURES ===
    st.subheader("📝 Statistiques des Candidatures")
    
    # Compte par statut
    statut_counts = {}
    for c in cand:
        s = normalize_status(c.get("statut", "en attente"))
        statut_counts[s] = statut_counts.get(s, 0) + 1
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("En attente", statut_counts.get("en attente", 0))
    with col2:
        st.metric("Acceptées", statut_counts.get("acceptée", 0))
    with col3:
        st.metric("Acceptées / rejetées", statut_counts.get("acceptée", 0) + statut_counts.get("rejetée", 0))
    
    st.caption("Répartition de l'état actuel de toutes les candidatures")
    
    st.divider()
    
    # === SECTION 2: ENTRETIENS PLANIFIÉS ===
    st.subheader("📅 Entretiens Planifiés")
    
    entres = [c for c in cand if c.get("entretien")]
    st.metric("Nombre d'entretiens planifiés", len(entres))
    
    if entres:
        # Compte simple sans graphiques complexes
        st.write(f"**Sur {total} candidatures** avoir des entretiens planifiés")
        
        # Affichage simple par ligne
        for c in entres[:5]:  # Affiche max 5 pour ne pas surcharger
            with st.expander(f"{c.get('entreprise', '')} – {c.get('poste', '')}"):
                st.write(f"📅 Date entretien : {c.get('entretien')}")
    if len(entres) > 5:
        st.write(f"*...et {len(entres) - 5} autres entretiens planifiés*")
    
    st.divider()
    
    # === SECTION 3: RELANCES ===
    st.subheader("📨 Relances Planifiées")
    
    relances = [c for c in cand if c.get("relance") and not c.get("relance_effectuee")]
    st.metric("Relances non effectuées", len(relances))
    
    if relances:
        st.write(f"**{len(relances)} relances en attente**")
        for c in relances[:3]:  # Affiche max 3
            with st.expander(f"{c.get('entreprise', '')} – relance {c.get('relance', '')}"):
                st.write(f"📅 Date relance : {c.get('relance')}")
                st.write(f"📝 Notes : {c.get('notes', '')[:50] if c.get('notes') else ''}...")
    if len(relances) > 3:
        st.write(f"*...et {len(relances) - 3} autres relances en attente*")
    
    st.divider()
    
    # === SECTION 4: RELANCES EFFECTUÉES ===
    st.subheader("✅ Relances Effectuées")
    
    relances_effectuees = [c for c in cand if c.get("relance_effectuee")]
    st.metric("Relances effectuées", len(relances_effectuees))
    
    if relances_effectuees:
        st.write(f"**{len(relances_effectuees)} relances** ont été suivies")
        for c in relances_effectuees[:3]:
            with st.expander(f"{c.get('entreprise', '')} – relance effectuée"):
                st.write(f"📅 Date relance : {c.get('relance_date', '')}")
    
    st.divider()
    
    # === SECTION 5: INFO SUPPLÉMENTAIRES ===
    st.subheader("ℹ️ Informations Supplémentaires")
    
    col1, col2 = st.columns(2)
    with col1:
        st.write(f"**Candidatures totales** : {total}")
    with col2:
        nb_entres = len(entres)
        nb_rel = len(relances) + len(relances_effectuees)
        st.write(f"**Candidatures avec action** : {nb_entres + nb_rel} sur {total}")

def page_ajouter(edit_id=None):
    """Page pour ajouter ou modifier une candidature."""
    st.title("➕ Nouvelle candidature" if not edit_id else "✏️ Modifier candidature")
    if edit_id and st.button("Annuler la modification", key="cancel_edit"):
        st.session_state.pop("editing_candidature_id", None)
        st.rerun()
    
    # Charger les données existantes si édition
    if edit_id:
        data = load()
        existing = None
        for c in data:
            if c["id"] == edit_id:
                existing = c
                break
        
        if existing is None:
            st.error("Candidature introuvable")
            return
        
        # Pré-remplir avec les valeurs existantes
        entreprise = existing.get("entreprise", "")
        poste = existing.get("poste", "")
        # Gestion de la date - pas de datetime.town() ici
        date_existante = existing.get("date", "")
        if isinstance(date_existante, str) and date_existante:
            try:
                from datetime import datetime as dt
                date = dt.fromisoformat(date_existante)
            except:
                date = st.date_input("Date").date() if hasattr(st, 'date_input') else datetime.today()
        else:
            date = st.date_input("Date").date() if hasattr(st, 'date_input') else datetime.today()
        
        # Statut pré-rempli
        statut = normalize_status(existing.get("statut", "en attente"))
        notes = existing.get("notes", "")
        cv_name = existing.get("cv_path", "")
        lettre_name = existing.get("lettre_path", "")
    else:
        entreprise = ""
        poste = ""
        statut = "en attente"
        notes = ""
        date = st.date_input("Date") 
        notes = ""
        cv_name = ""
        lettre_name = ""
    
    with st.form("new_cand", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            entreprise = st.text_input("Entreprise", value=entreprise)
            poste = st.text_input("Poste", value=poste)
            date = st.date_input("Date", value=date)
        with col2:
            options_statut = STATUSES
            index_statut = 0
            if statut in options_statut:
                index_statut = options_statut.index(statut)
            statut = st.selectbox("Statut", options_statut, index=index_statut)
            notes = st.text_area("Notes", value=notes)
        cv_file = st.file_uploader("Télécharger CV (optionnel)", type=["pdf", "doc", "docx"])
        lettre_file = st.file_uploader("Télécharger Lettre de motivation (optionnel)", type=["pdf", "doc", "docx"])
        submitted = st.form_submit_button("Enregistrer")
    
    if submitted and entreprise and poste:
        # Gestion des fichiers
        cv_name = ""
        lettre_name = ""
        if cv_file:
            cv_name = save_uploaded_file(cv_file, FILES_FOLDER, f"cv_{edit_id or ''}_{cv_file.name}" if edit_id else cv_file.name)
        if lettre_file:
            lettre_name = save_uploaded_file(lettre_file, FILES_FOLDER, f"lettre_{edit_id or ''}_{lettre_file.name}" if edit_id else lettre_file.name)
        
        # Formatage de la date - pas de datetime.town() problématique
        from datetime import datetime as dt
        date_str = date.strftime("%Y-%m-%d") if hasattr(date, 'strftime') else str(date)
        
        if edit_id:
            changes = {
                "entreprise": entreprise,
                "poste": poste,
                "date": date_str,
                "statut": statut,
                "notes": notes,
            }
            if cv_file:
                changes["cv_path"] = cv_name
            if lettre_file:
                changes["lettre_path"] = lettre_name

            if not update_candidature(edit_id, **changes):
                st.error("Impossible de trouver cette candidature.")
                return
            st.session_state.pop("editing_candidature_id", None)
            st.success("Modifications enregistrées !")
            st.rerun()
        else:
            c = {
                "id": next_candidature_id(load()),
                "entreprise": entreprise,
                "poste": poste,
                "date": date_str,
                "statut": statut,
                "notes": notes,
                "cv_path": cv_name,
                "lettre_path": lettre_name,
            }
            data = load() + [c]
            save(data)
            st.success("Candidature enregistrée !")
            st.rerun()


def page_gestion():
    """Page de gestion des candidatures."""
    st.title("📝 Gestion des candidatures")
    editing_id = st.session_state.get("editing_candidature_id")
    if editing_id:
        page_ajouter(edit_id=editing_id)
        return

    cand = load()
    if not cand:
        st.info("Aucune candidature pour le moment. Ajoutez-en une ci-dessus.")
        return

    query = st.text_input("Rechercher par entreprise ou poste")
    filtered = [
        c for c in cand
        if query.lower() in c.get("entreprise", "").lower()
        or query.lower() in c.get("poste", "").lower()
    ] if query else cand

    st.write(f"{len(filtered)} candidature(s) trouvée(s)")
    for c in filtered:
        with st.expander(f"{c.get('entreprise', '')} – {c.get('poste', '')}"):
            st.write(f"**ID :** {c.get('id')}")
            st.write(f"**Date candidature :** {c.get('date')}")
            st.write("**Statut :**")
            display_status(c.get("statut", "en attente"))
            if c.get("entretien"):
                st.write(f"**Entretien :** {c['entretien']}")
            if c.get("relance"):
                st.write(f"**Relance prévue :** {c['relance']}")
                st.write(f"**Relance effectuée :** {'Oui' if c.get('relance_effectuee') else 'Non'}")
                if not c.get('relance_effectuee'):
                    if st.button(f"Marquer relance comme effectuée", key=f"rel_{c['id']}"):
                        data = load()
                        for cand in data:
                            if cand["id"] == c["id"]:
                                cand["relance_effectuee"] = True
                                cand["relance_date"] = datetime.today().isoformat()
                                break
                        save(data)
                        st.success("Relance marquée comme effectuée")
                        st.rerun()
            st.write(f"**Notes :** {c.get('notes', '')}")
            if st.button("Supprimer", key=f"del_{c['id']}_{c['entreprise'][:8]}"):
                data = [x for x in cand if x["id"] != c["id"]]
                save(data)
                st.success("Supprimée")
                st.rerun()
            if st.button("Modifier", key=f"edit_{c['id']}_{c['entreprise'][:8]}"):
                st.session_state["editing_candidature_id"] = c["id"]
                st.rerun()


def page_entretiens():
    """Page de planification des entretiens avec export ICS."""
    st.title("📅 Planification des entretiens")
    cand = load()
    
    # Récupérer tous les entretiens (candidatures avec date d'entretien)
    entres = [c for c in cand if c.get("entretien")]
    
    # --- Formulaire Ajouter un nouvel entretien ---
    st.subheader("➕ Ajouter un nouvel entretien")
    with st.form("new_entretien_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            entreprise = st.text_input("Entreprise", value="")
            poste = st.text_input("Poste", value="")
            date_entretien = st.date_input("Date entretien", value=None)
        with col2:
            st.write("")  
            st.write("")  
            st.write("**Format pour Google Calendar**")
            st.caption("Date au format JJ/MM/AAAA")
        submitted = st.form_submit_button("Ajouter entretien")
        
        if submitted and entreprise and poste and date_entretien:
            # Créer une nouvelle candidature avec entretien
            nouvelle_id = next_candidature_id(cand)
            # Utiliser la date directement depuis st.date_input
            date_str = date_entretien.strftime("%Y-%m-%d") if date_entretien else None
            nouvelle_cand = {
                "id": nouvelle_id,
                "entreprise": entreprise,
                "poste": poste,
                "date": datetime.today().strftime("%Y-%m-%d") if date_entretien else "",
                "statut": "en attente",
                "notes": "",
                "cv_path": "",
                "lettre_path": "",
                "lien": "",
                "entretien": date_str,
                "relance": None,
                "modèle_email": "standard",
                "relance_effectuee": False,
                "relance_date": None,
            }
            cand.append(nouvelle_cand)
            save(cand)
            st.success(f"Entretien ajouté pour {entreprise} – {poste}")
            st.rerun()
    
    st.divider()
    
    # --- Tableau des entretiens existants ---
    st.subheader("📋 Entretiens planifiés")
    
    if not entres:
        st.info("Aucun entretien planifié pour le moment. Ajoutez-en un ci-dessus.")
        return
    
    # Trier par date
    entres_tries = sorted(entres, key=lambda c: c.get("entretien") or "")
    
    # En-têtes du tableau
    col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 1, 1])
    with col1:
        st.write("**Entreprise**")
    with col2:
        st.write("**Poste**")
    with col3:
        st.write("**Date**")
    with col4:
        st.write("**Google Cal**")
    with col5:
        st.write("**Suppr.**")
    
    for c in entres_tries:
        with st.container():
            col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 1, 1])
            with col1:
                st.write(f"{c.get('entreprise', '')}")
            with col2:
                st.write(f"{c.get('poste', '')}")
            with col3:
                date_str = c.get("entretien", "")
                if date_str:
                    try:
                        st.write(pd.to_datetime(date_str).strftime("%d/%m/%Y"))
                    except:
                        st.write(date_str)
                else:
                    st.write("-")
            with col4:
                # Bouton Google Calendar
                # Génère le lien/le fichier ICS
                from datetime import datetime as dt
                try:
                    d = dt.fromisoformat(date_str) if date_str else dt.today()
                    ics_content = f"""BEGIN:VCALENDAR\nVERSION:2.0\nPRODID:-//Gestionnaire Prospection//FR//EN\nBEGIN:VEVENT\nUID:{c['id']}-{date_str.replace('-','') if date_str else ''}\nDTSTAMP:{dt.utcnow().strftime('%Y%m%dT%H%M%S')}\nDTSTART;VALUE=DATE:{date_str.replace('-','') if date_str else ''}\nDTEND;VALUE=DATE:{date_str.replace('-','') if date_str else ''}\nSUMMARY:{c.get('entreprise', '')} - {c.get('poste', '')}\nDESCRIPTION:Entretien d'embauche pour le poste de {c.get('poste', '')} chez {c.get('entreprise', '')}\nEND:VEVENT\nEND:VCALENDAR"""
                    st.download_button(
                        "📥 ICS",
                        data=ics_content,
                        file_name=f"entretien_{c['id']}.ics",
                        mime="text/calendar",
                        help="Exporter vers Google Calendar"
                    )
                except:
                    st.button("ICS", disabled=True)
            with col5:
                # Bouton supprimer
                if st.button("Supprimer", key=f"del_{c['id']}", help="Supprimer cet entretien"):
                    # Supprimer la candidature associée
                    nouvelle_list = [x for x in cand if x["id"] != c["id"]]
                    save(nouvelle_list)
                    st.success("Entretien supprimé")
                    st.rerun()

def page_rapports():
    """Page des rapports et statistiques (version simplifiée)."""
    st.title("📈 Rapports et statistiques")
    cand = load()
    if not cand:
        st.info("Aucune donnée pour générer des rapports pour le moment.")
        return
    # Pas besoin de plotly/pandas - utilisation directe
    df = cand
    
    st.subheader("Vue d'ensemble")
    st.metric("Total candidatures", len(df))
    
    # Répartition par statut (compte manuel)
    st.write("#### Répartition par statut")
    statut_counts = {}
    for c in df:
        s = normalize_status(c.get("statut", "en attente"))
        statut_counts[s] = statut_counts.get(s, 0) + 1
    for statut, count in statut_counts.items():
        st.write(f"- **{statut}** : {count}")
    
    # Entretiens planifiés
    st.write("#### Entretiens planifiés")
    entres = [c for c in df if c.get("entretien")]
    st.metric("Entretiens planifiés", len(entres))
    
    # Suivi des relances
    st.write("#### Suivi des relances")
    relances = [c for c in df if c.get("relance_effectuee")]
    st.metric("Relances effectuées", len(relances))
    if len(df) > 0:
        st.metric("Taux de relance", f"{(len(relances)/len(df)*100):.1f}%")


def page_historique_archivage():
    """Page d'historique et d'archivage."""
    st.title("📚 Historique et archivage")
    cand = load()
    if not cand:
        st.info("Aucune candidature pour le moment.")
        return
    actives = [c for c in cand if normalize_status(c.get("statut", "en attente")) not in ("rejetée", "acceptée")]
    archives = [c for c in cand if normalize_status(c.get("statut", "en attente")) in ("rejetée", "acceptée")]
    st.subheader("Candidatures actives")
    st.write(f"{len(actives)} candidature(s) en cours")
    if actives:
        for c in actives:
            with st.expander(f"{c.get('entreprise', '')} – {c.get('poste', '')}"):
                st.write("**Statut :**")
                display_status(c.get("statut", "en attente"))
                st.write(f"**Date candidature :** {c.get('date')}")
                if st.button("Archiver", key=f"arch_{c['id']}"):
                    st.success("Candidature marquée comme archivée")
                    st.rerun()
    else:
        st.success("Aucune candidature en cours !")
    st.divider()
    st.subheader("Historique archivé")
    st.write(f"{len(archives)} candidature(s) archivée(s)")
    if archives:
        for c in archives:
            with st.expander(f"{c.get('entreprise', '')} – {c.get('poste', '')}"):
                st.write("**Statut :**")
                display_status(c.get("statut", "en attente"))
                st.write(f"**Date candidature :** {c.get('date')}")
                if st.button("Supprimer définitivement", key=f"del_arch_{c['id']}"):
                    data = [x for x in cand if x["id"] != c["id"]]
                    save(data)
                    st.success("Supprimée définitivement")
                    st.rerun()
    else:
        st.info("Aucune candidature archivée pour le moment.")
    st.divider()
    if st.button("Exporter toutes les données"):
        data = load()
        export_path = Path("data") / "candidatures_exportees.json"
        export_path.parent.mkdir(parents=True, exist_ok=True)
        export_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        st.success(f"Données exportées vers {export_path}")


def page_relances():
    """Page de planification et suivi des relances par entreprise."""
    st.title("📨 Relances et communication")
    cand = load()
    
    # Regroupement des relances par entreprise
    # On extrait toutes les candidatures ayant une relance planifiée ou effectuée
    candidatures_avec_relance = [c for c in cand if c.get("relance") or c.get("relance_effectuee")]
    
    # Création d'un dictionnaire pour regrouper par entreprise
    entreprises_relances = {}
    for c in candidatures_avec_relance:
        entreprise = c.get("entreprise", "")
        if entreprise not in entreprises_relances:
            entreprises_relances[entreprise] = []
        entreprises_relances[entreprise].append(c)
    
    # --- Section : Affichage des relances par entreprise ---
    st.subheader("📊 Relances par entreprise")
    
    if not entreprises_relances:
        st.info("Aucune relance planifiée pour le moment. Ajoutez-en une ci-dessous.")
        # Tout de même montrer le formulaire d'ajout
        st.divider()
        st.subheader("➕ Ajouter une nouvelle relance")
        st.write("Cela créera une nouvelle candidature avec relance planifiée")
        
        with st.form("new_relance_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                entreprise = st.text_input("Entreprise", value="")
                poste = st.text_input("Poste", value="")
            with col2:
                date_relance = st.date_input("Date relance", value=None)
                modèle_email = st.selectbox("Modèle d'email", ["standard", "formel", "décontracté", "personnalisé"])
            notes = st.text_area("Notes sur la relance")
            submitted = st.form_submit_button("Enregistrer la relance")
            
            if submitted and entreprise and poste:
                # Créer une nouvelle candidature avec relance
                nouvelle_id = next_candidature_id(cand)
                date_relance_str = date_relance.strftime("%Y-%m-%d") if date_relance else None
                
                nouvelle_cand = {
                    "id": nouvelle_id,
                    "entreprise": entreprise,
                    "poste": poste,
                    "date": datetime.today().strftime("%Y-%m-%d") if date_relance else "",
                    "statut": "en attente",
                    "notes": notes,
                    "cv_path": "",
                    "lettre_path": "",
                    "lien": "",
                    "relance": date_relance_str,
                    "relance_effectuee": False,
                    "relance_date": None,
                    "modèle_email": modèle_email,
                }
                cand.append(nouvelle_cand)
                save(cand)
                st.success(f"Relance planifiée pour {entreprise} – {poste} le {date_relance}")
                st.rerun()
        
        st.divider()
        st.info("Les relances s'afficheront ci-dessus une fois planifiées.")
        return
    
    # --- Tableau des relances par entreprise ---
    st.write(f"**{len(entreprises_relances)} entreprise(s)** avec relance planifiée")
    
    for entreprise, relances in entreprises_relances.items():
        st.write(f"### {entreprise} ({len(relances)} relance(s))")
        
        # Tableau pour cette entreprise
        col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 1, 1])
        with col1:
            st.write("**Poste**")
        with col2:
            st.write("**Date relance**")
        with col3:
            st.write("**Statut**")
        with col3:
            st.write("**Modèle**")
        with col4:
            st.write("**Action**")
        
        for c in relances:
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([3, 2, 1, 1, 1])
                with col1:
                    st.write(f"{c.get('poste', '')}")
                with col2:
                    date_str = c.get("relance", "")
                    if date_str:
                        try:
                            from datetime import datetime as dt
                            d = dt.fromisoformat(date_str)
                            st.write(d.strftime("%d/%m/%Y"))
                        except:
                            st.write(date_str)
                    else:
                        st.write("-")
                with col3:
                    statut = "Effectuée" if c.get("relance_effectuee") else "Non effectuée"
                    st.write(statut)
                with col4:
                    modèle = c.get("modèle_email", "standard")
                    st.write(modèle)
                with col5:
                    # Bouton modifier
                    if st.button("Modifier", key=f"mod_rel_{c['id']}_{entreprise}", help="Modifier cette relance"):
                        st.session_state[f"rel_mod_id_{c['id']}"] = c["id"]
                        st.session_state[f"rel_mod_entre_{c['id']}"] = c.get("entreprise", "")
                        st.session_state[f"rel_mod_post_{c['id']}"] = c.get("poste", "")
                        st.session_state[f"rel_mod_date_{c['id']}"] = c.get("relance", "")
                        st.session_state[f"rel_mod_modele_{c['id']}"] = c.get("modèle_email", "standard")
                        st.session_state[f"rel_mod_notes_{c['id']}"] = c.get("notes", "")
                        st.rerun()
                    
                    # Bouton marquer comme effectuée
                    if not c.get("relance_effectuee"):
                        if st.button("Marker effectuée", key=f"eff_{c['id']}_{entreprise}", help="Marker relance comme effectuée"):
                            for candidature in cand:
                                if candidature["id"] == c["id"]:
                                    candidature["relance_effectuee"] = True
                                    candidature["relance_date"] = datetime.today().strftime("%Y-%m-%d")
                                    break
                            save(cand)
                            st.success("Relance marquée comme effectuée")
                            st.rerun()
                    
                    # Bouton supprimer
                    if st.button("Supprimer", key=f"del_{c['id']}_{entreprise}", help="Supprimer cette relance"):
                        # Supprimer la candidature
                        nouvelle_list = [x for x in cand if x["id"] != c["id"]]
                        save(nouvelle_list)
                        st.success("Relance supprimée")
                        st.rerun()
    
    # --- Section : Ajout rapide ---
    st.divider()
    st.subheader("➕ Ajouter une relance rapide")
    st.write("Cela créera une nouvelle candidature avec relance planifiée")
    
    with st.form("quick_relance_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            eq = st.text_input("Entreprise", value="")
            po = st.text_input("Poste", value="")
        with col2:
            dr = st.date_input("Date relance", value=None)
            me = st.selectbox("Modèle", ["standard", "formel", "décontracté", "personnalisé"])
        nt = st.text_area("Notes", value="")
        qf = st.form_submit_button("Ajouter")
        
        if qf and eq and po:
            nouvelle_id = next_candidature_id(cand)
            date_relance_str = dr.strftime("%Y-%m-%d") if dr else None
            
            nouvelle_cand = {
                "id": nouvelle_id,
                "entreprise": eq,
                "poste": po,
                "date": datetime.today().strftime("%Y-%m-%d"),
                "statut": "en attente",
                "notes": nt,
                "cv_path": "",
                "lettre_path": "",
                "lien": "",
                "relance": date_relance_str,
                "relance_effectuee": False,
                "relance_date": None,
                "modèle_email": me,
            }
            cand.append(nouvelle_cand)
            save(cand)
            st.success(f"Relance ajoutée pour {eq} – {po}")
            st.rerun()


def main():
    st.sidebar.title("Gestionnaire Prospection")
    choix = st.sidebar.radio(
        "Aller à",
        [
            "Tableau de bord",
            "Ajouter candidature",
            "Relances",
            "Gestion des candidatures",
            "Planification des entretiens",
            "Rapports et statistiques",
            "Historique et archivage",
        ],
    )
    if choix == "Tableau de bord":
        page_dashboard()
    elif choix == "Ajouter candidature":
        page_ajouter()    
    elif choix == "Relances":
        page_relances()
    elif choix == "Gestion des candidatures":
        page_gestion()
    elif choix == "Planification des entretiens":
        page_entretiens()
    elif choix == "Rapports et statistiques":
        page_rapports()
    elif choix == "Historique et archivage":
        page_historique_archivage()


if __name__ == "__main__":
    main()

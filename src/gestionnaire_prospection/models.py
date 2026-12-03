from datetime import datetime


class Candidature:
    """Represents a job application with tracking details."""

    def __init__(
        self,
        id: str,
        entreprise: str,
        poste: str,
        date_candidature: datetime,
        statut: str = "en cours",
        notes: str = "",
        fichier_cv: str = "",
        fichier_lettre_motivation: str = "",
        lien_offre: str = "",
        date_entretien: datetime | None = None,
        relance_prevue: datetime | None = None,
    ):
        self.id = id
        self.entreprise = entreprise
        self.poste = poste
        self.date_candidature = date_candidature
        self.statut = statut
        self.notes = notes
        self.fichier_cv = fichier_cv
        self.fichier_lettre_motivation = fichier_lettre_motivation
        self.lien_offre = lien_offre
        self.date_entretien = date_entretien
        self.relance_prevue = relance_prevue

    def to_dict(self):
        return {
            "id": self.id,
            "entreprise": self.entreprise,
            "poste": self.poste,
            "date_candidature": self.date_candidature.isoformat(),
            "statut": self.statut,
            "notes": self.notes,
            "fichier_cv": self.fichier_cv,
            "fichier_lettre_motivation": self.fichier_lettre_motivation,
            "lien_offre": self.lien_offre,
            "date_entretien": self.date_entretien.isoformat() if self.date_entretien else None,
            "relance_prevue": self.relance_prevue.isoformat() if self.relance_prevue else None,
        }

    @staticmethod
    def from_dict(d):
        date_candidature = datetime.fromisoformat(d["date_candidature"])
        date_entretien = None
        if d.get("date_entretien"):
            date_entretien = datetime.fromisoformat(d["date_entretien"])
        relance_prevue = None
        if d.get("relance_prevue"):
            relance_prevue = datetime.fromisoformat(d["relance_prevue"])
        return Candidature(
            id=d["id"],
            entreprise=d["entreprise"],
            poste=d["poste"],
            date_candidature=date_candidature,
            statut=d.get("statut", "en cours"),
            notes=d.get("notes", ""),
            fichier_cv=d.get("fichier_cv", ""),
            fichier_lettre_motivation=d.get("fichier_lettre_motivation", ""),
            lien_offre=d.get("lien_offre", ""),
            date_entretien=date_entretien,
            relance_prevue=relance_prevue,
        )

    def __repr__(self):
        return f"Candidature({self.poste} chez {self.entreprise})"
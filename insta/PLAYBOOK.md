# Playbook — carrousels Instagram Panier Malin

Compte : **@paniermalin.site** (Windsor.ai, connecteur `instagram`, compte `17841475721448562`).
Appli : Panier Malin (paniermalin.site) — recettes selon ton budget, liste de courses prête, scan du frigo + alertes péremption, scan du ticket de caisse qui montre les dépenses inutiles.
Angle : mélanger **économies** (budget, anti-gaspi) et **facilité** (plus besoin de réfléchir à quoi manger). Cible : foyers, surtout 30 ans et +.

## Objectif
Trouver le format qui marche, puis le répliquer. 3 posts par jour, formats et longueurs qui varient.
Indicateur principal : **enregistrements + partages par post**, puis portée et abonnés gagnés (media_follows).

## Règles de création (toujours)
- Tout faire pour que le post devienne viral : hook fort en slide 1 qui donne envie de swiper, une promesse claire, contenu utile à enregistrer, appel à l'action (enregistrer / envoyer à quelqu'un / commenter) en dernière slide.
- Varier la longueur : court 3–5 slides, moyen 6–7, long 8–10.
- Varier les mots d'une slide à l'autre (ne pas répéter le même mot partout).
- Pas de faux chiffres : jamais de statistique inventée. Les prix sont « indicatifs » et les calculs vérifiés (additionner en Python avant de rendre).
- Ne jamais mentionner « Gratte et épargne ». Le compte s'appelle Panier Malin.
- Photos : uniquement celles du dossier `photos/` (libres de droits, CC0). Le nom du fichier décrit la photo. Ne jamais utiliser une photo trouvée ailleurs sur internet.
- Pas de personnages ou marques protégés, pas de logos de supermarchés.
- Légende : 1re ligne = hook, une question pour faire commenter, « 📌 Enregistre… », une phrase sur Panier Malin + « lien en bio », 5 à 8 hashtags FR.

## Formats à tester (faire tourner)
| Format | Longueur | Idée |
|---|---|---|
| Liste d'erreurs | 6–8 | « X erreurs qui font exploser ton budget courses » |
| Ticket de caisse | 8–10 | menu de la semaine pour N personnes avec prix par plat (kind `ticket`) |
| Astuces + photo | 3–5 | une astuce anti-gaspi avec photo en couverture |
| Avant / après | 4–6 | « ce que j'achetais » vs « ce que j'achète maintenant » |
| Recette express | 5–7 | 1 recette à moins de X €, ingrédients + étapes |
| Quiz / question | 3–4 | « Tu ferais quoi avec ces 5 restes ? » → réponse en dernière slide |
| Gros chiffre | 3–5 | un calcul simple et vérifiable (kind `big`) |
| Checklist à enregistrer | 4–6 | « À vérifier dans ton frigo avant de faire les courses » |

Une fois qu'un format gagne nettement (≥ 2× la moyenne sur au moins 3 posts), lui donner 1 créneau sur 3 chaque jour, et continuer à tester les autres sur les 2 autres créneaux.

## Outils
- `gen.py spec.json dossier` : génère les slides 1080×1350 JPEG (voir les `kind` en haut du fichier ; exemples dans `specs/`).
- Thèmes : `creme`, `vert`, `jaune`, `nuit`.
- `journal.json` : une ligne par carrousel (date, creneau, agent, sujet, format, nb_slides, photos, statut, media_id). Ne jamais refaire un sujet déjà présent.

# Playbook — carrousels Instagram Panier Malin

> **10/12/2026 — NOUVEAU FORMAT UNIQUE : « 7 plats de la semaine ».** Demandé par le propriétaire : on arrête tous les anciens formats (listes, tickets, quiz, Reels…). Les 3 publications du jour (matin, midi, soir) sont TOUTES des slideshows « 7 plats de la semaine ». La section ci-dessous prime sur tout le reste du fichier.

## Format « 7 plats de la semaine » (#PanierMalinPlats)
Pourquoi : sur TikTok, les slideshows de plats qui donnent faim sont ceux qui ont le mieux marché ; les gens les **enregistrent** pour avoir des idées de repas. Le hook vend l'envie de manger, l'appli n'arrive qu'à la fin, comme la réponse.

Structure : 9 slides, kinds de `gen.py` :
1. `dish_cover` — la photo la plus appétissante des 7 + titre court style TikTok + `sub` « 📌 enregistre pour cette semaine » (ou variante).
2–8. `dish` × 7 — un plat par slide : `day` LUNDI → DIMANCHE, `name` (nom simple et familier, ≤ 32 caractères), `info` (« 20 min », « 4 pers. », « 1 poêle », « sans four »… — jamais de prix inventé).
9. `app` — l'appli comme réponse : `title` (« Ce menu, je ne l'ai pas cherché 3 heures 👀 », « Mon menu se fait tout seul chaque dimanche », « Et la liste de courses ? Déjà faite. »…), `text` (une phrase : l'appli fait le menu de la semaine selon ton budget + la liste de courses), `menu` = les 7 [jour, plat, photo] du post. Ne mets `total` que si tu peux le justifier ; sinon le badge affiche « Selon ton budget ».

Thèmes (un thème jamais fait dans journal.json, varier chaque jour) — exemples : dîners réconfortants d'hiver, repas en 20 min, plats que les enfants finissent, plats à 1 poêle, dîners sans four, batch cooking du dimanche, plats « comme au resto » faits maison, recettes avec du poulet, végétarien gourmand, plats à moins de 3 € la part (seulement si vérifiable), plats de Noël/fêtes en décembre, cuisine du monde (curry, tacos, ramen…).
Créneaux : Matin = thème « rapide / simple », Midi = thème « envie / gourmand », Soir = thème « famille / budget ». Ne jamais reprendre la même combinaison de plats ; un même plat au plus 1 fois tous les 3 jours.

Hooks (slide 1, ≤ 6 mots, gros texte blanc contour noir) : « 7 dîners pour cette semaine », « Quoi manger cette semaine ? », « Ton menu de la semaine 🍝 », « 7 plats qui réchauffent », « Dîners faciles cette semaine », « 7 repas que mes enfants finissent ». Pas de point d'interrogation partout : varier.

Photos (le plus important) :
- Elles doivent donner FAIM : plat fini, lumière chaude, gros plan, fromage qui file, sauce brillante. Pas de crudités tristes, pas d'emballages, pas de photo floue ni sombre.
- Source : API Pexels (licence libre, usage commercial OK). `curl -s -H "Authorization: $PEXELS_KEY" "https://api.pexels.com/v1/search?query=<plat en anglais>&orientation=portrait&per_page=15"`, puis télécharge `src.large2x` dans `photos/pexels/<id>.jpg` et passe ce chemin absolu à `gen.py` (champ `photo`). Garde l'id Pexels et le photographe dans le journal.
- **Regarde chaque photo** (outil Read) avant de l'utiliser : elle doit montrer exactement le plat nommé et être appétissante. Si aucune ne convient, change de plat, jamais de photo approximative.
- Pas de personne sur les photos (ou seulement des mains), pas de logo ni de marque visible.
- Si l'API Pexels ne répond pas : NE PUBLIE RIEN, préviens le propriétaire.

Légende : 1re ligne = hook + emoji ; « Lequel tu fais en premier ? 1 à 7 👇 » ; « 📌 Enregistre pour tes courses de la semaine » ; « Mon menu (et la liste de courses) sort tout seul de Panier Malin, selon mon budget → lien en bio » ; 5 à 7 hashtags FR (#ideerepas #menudelasemaine #recettefacile #dinerrapide #batchcooking…) + **#PanierMalinPlats** obligatoire.
Journal : `format` = « 7 plats de la semaine », `nb_slides` 9, `sujet` = le thème, + `plats` (liste des 7).

---

# Ancien playbook (formats arrêtés le 10/12, garder pour les outils et les règles générales)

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
- Photos : celles du dossier `photos/` (CC0) ou de l'API Pexels (voir format 7 plats). Jamais d'autre source.
- Pas de personnages ou marques protégés, pas de logos de supermarchés.
- Légende : 1re ligne = hook, une question pour faire commenter, « 📌 Enregistre… », une phrase sur Panier Malin + « lien en bio », 5 à 8 hashtags FR, et **toujours** le hashtag de format ci-dessous (c'est lui qui permet au tableau de bord de comparer les formats).

## Formats à tester (faire tourner)
| Format | Hashtag de format | Longueur | Idée |
|---|---|---|---|
| Liste d'erreurs | #PanierMalinListe | 6–8 | « X erreurs qui font exploser ton budget courses » |
| Ticket de caisse | #PanierMalinTicket | 8–10 | menu de la semaine pour N personnes avec prix par plat (kind `ticket`) |
| Astuces + photo | #PanierMalinAstuce | 3–5 | une astuce anti-gaspi avec photo en couverture |
| Avant / après | #PanierMalinAvantApres | 4–6 | « ce que j'achetais » vs « ce que j'achète maintenant » |
| Recette express | #PanierMalinRecette | 5–7 | 1 recette à moins de X €, ingrédients + étapes |
| Quiz / question | #PanierMalinQuiz | 3–4 | « Tu ferais quoi avec ces 5 restes ? » → réponse en dernière slide |
| Gros chiffre | #PanierMalinChiffre | 3–5 | un calcul simple et vérifiable (kind `big`) |
| Checklist à enregistrer | #PanierMalinChecklist | 4–6 | « À vérifier dans ton frigo avant de faire les courses » |
| Reel téléphone | #PanierMalinReel | 20–30 s | vidéo « téléphone 3D » qui montre l'appli (voir section Reels) |

Une fois qu'un format gagne nettement (≥ 2× la moyenne sur au moins 3 posts), lui donner 1 créneau sur 3 chaque jour, et continuer à tester les autres sur les 2 autres créneaux.

## Reels (vidéo) — 1 par jour, créneau Midi
Demandé par le propriétaire le 30/11 : faire aussi des vidéos, dans le style d'un Reel déjà viral (appli « Trim ») adapté à notre niche.
Le style : fond crème, phrase courte en haut qui apparaît mot par mot (un mot ou groupe surligné en jaune), un téléphone incliné en 3D au centre qui montre l'appli Panier Malin, des cartes qui « sortent » de l'écran (notifications, étiquettes de scan, recettes, total du ticket), une scène toutes les 2 à 3 s, 20 à 30 s au total.
Structure qui a marché : 1) hook qui interpelle (« Arrête de jeter TES COURSES, ») 2) le problème en 2 phrases 3) la solution montrée écran par écran (scan du frigo → alerte avant la date → recette avec les restes → réglage activé → ticket de caisse) 4) « C'est tout. » 5) « Panier Malin. » 6) « Commente MALIN » + « le lien est en bio ».
- Moteur : `python3 insta/reel.py spec.json insta/reels/AAAA-MM-JJ-sujet contact` (planche contact à regarder avec Read) puis sans `contact` → `reel.mp4` + `cover.jpg`. Écrans : frigo, lock, notifs, scan, recettes, reglages, ticket, accueil, logo, cta (contenu des écrans modifiable en haut de reel.py : FRIGO, NOTIFS, TICKET, REGL). Exemple : `specs/reel_2026-11-30_frigo.json`.
- Chaque Reel garde la même mécanique mais change d'angle : budget (ticket), anti-gaspi (frigo), « plus besoin de réfléchir à quoi manger » (recettes), liste de courses, etc. Ne jamais refaire un angle déjà dans le journal ; adapter les textes des écrans au sujet.
- Une ligne par phrase, ≤ 24 caractères à 72 px (≤ 12 à 128 px) ; vérifier sur la planche contact qu'aucun texte ne déborde.
- Publication : action Windsor `create_video_post` avec `video_url` = https://raw.githubusercontent.com/martindenoel2009-cmyk/gratte-et-pargne-/insta/insta/<dossier>/reel.mp4, `cover_url` = …/cover.jpg, `share_to_feed` true.
- Journal : `format` « Reel téléphone », `nb_slides` = nombre de scènes, `type` « reel ». Les agents Matin et Soir ne publient jamais une ligne « Reel téléphone ».

## Outils
- `gen.py spec.json dossier` : génère les slides 1080×1350 JPEG (voir les `kind` en haut du fichier ; exemples dans `specs/`).
- Thèmes : `creme`, `vert`, `jaune`, `nuit`.
- Le champ `format` du journal reprend exactement le nom de la 1re colonne du tableau.
- `journal.json` : une ligne par carrousel (date, creneau, agent, sujet, format, nb_slides, photos, statut, media_id). Ne jamais refaire un sujet déjà présent.

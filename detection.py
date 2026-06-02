import random
import math
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.animation as animation
from collections import defaultdict
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

random.seed(42)


# 1. PALETTE DE COULEURS DFS


# Palette de couleurs pour les couleurs DFS (1, 2, 3, ...)
PALETTE_DFS = [
    "#EF9F27",  # couleur 1 
    "#639922",  # couleur 2
    "#E24B4A",  # couleur 3 
    "#00BFFF",  # couleur 4 
    "#FF00FF",  # couleur 5 
    "#9B59B6",  # couleur 6 
    "#FFD93D",  # couleur 7 
    "#1ABC9C",  # couleur 8 
    "#E67E22",  # couleur 9 
    "#2ECC71",  # couleur 10 
]

def couleur_dfs(c):
    return PALETTE_DFS[(c - 1) % len(PALETTE_DFS)]


# 2. SAISIE UTILISATEUR


def saisir_parametres():
    print("\n")
    print("PARAMÈTRES DU RÉSEAU")

    while True:
        try:
            n = int(input("Nombre d'étudiants (minimum 50) : "))
            if n >= 50:
                break
            print("Veuillez entrer un nombre >= 50.")
        except ValueError:
            print("Veuillez entrer un nombre entier.")

    p = (2 * math.log(n)) / n
    print(f"Probabilité calculée automatiquement : p = {p:.4f}")

    return n, p


# 3. GÉNÉRATION DES RÔLES


def generer_roles(n):
    roles = {}
    numeros = list(range(n))
    random.shuffle(numeros)

    n_fournisseurs  = max(1, int(n * 0.02))
    n_dealers       = max(2, int(n * 0.08))
    n_consommateurs = max(5, int(n * 0.25))
    n_neutres       = n - n_fournisseurs - n_dealers - n_consommateurs

    fournisseurs  = set(numeros[:n_fournisseurs])
    dealers       = set(numeros[n_fournisseurs : n_fournisseurs + n_dealers])
    consommateurs = set(numeros[n_fournisseurs + n_dealers :
                                n_fournisseurs + n_dealers + n_consommateurs])
    neutres       = set(numeros[n_fournisseurs + n_dealers + n_consommateurs:])

    for i in range(n):
        if   i in fournisseurs:  roles[i] = "fournisseur"
        elif i in dealers:       roles[i] = "dealer"
        elif i in consommateurs: roles[i] = "consommateur"
        else:                    roles[i] = "neutre"

    print(f"\nRépartition des rôles vrais :")
    print(f"  Fournisseurs  : {n_fournisseurs}")
    print(f"  Dealers       : {n_dealers}")
    print(f"  Consommateurs : {n_consommateurs}")
    print(f"  Neutres       : {n_neutres}")

    return roles, fournisseurs, dealers, consommateurs, neutres


# 4. CONSTRUCTION DU GRAPHE


def construire_reseau(n, p):
    print("\nConstruction du graphe non orienté connexe...")

    while True:
        G = nx.erdos_renyi_graph(n, p, seed=random.randint(0, 9999))
        G.remove_edges_from(nx.selfloop_edges(G))
        if nx.is_connected(G):
            break
        print("Graphe non connexe, régénération...")

    print(f"  Sommets : {G.number_of_nodes()}")
    print(f"  Arêtes  : {G.number_of_edges()}")
    return G


# 5. ÉTIQUETAGE DES SOMMETS


def etiqueter_sommets(G):
    print("\nÉtiquetage des sommets...")
    prefixes = ["032", "033", "034", "037", "038"]

    for v in G.nodes():
        G.nodes[v]['nom']  = f"Etudiant_{v}"
        G.nodes[v]['mail'] = f"etudiant{v}@gmail.com"
        G.nodes[v]['tel']  = random.choice(prefixes) + str(random.randint(1000000, 9999999))

    print(f"  {G.number_of_nodes()} sommets étiquetés.")
    return G

# ──────────────────────────────────────────────
# 6. DFS + COLORATION
# ──────────────────────────────────────────────

def dfs_coloration(G):

    print("\nParcours DFS + Coloration...")

    visites = set()
    couleur = {}

    sommet_depart = list(G.nodes())[0]
    pile = [sommet_depart]

    while pile:
        v = pile.pop()

        if v not in visites:
            visites.add(v)

            # Couleurs des voisins déjà colorés
            couleurs_voisins = set(
                couleur[u] for u in G.neighbors(v)
                if u in couleur
            )

            # Première couleur non utilisée
            c = 1
            while c in couleurs_voisins:
                c += 1
            couleur[v] = c

            for u in G.neighbors(v):
                if u not in visites:
                    pile.append(u)

    nb_couleurs = max(couleur.values())
    print(f"  Nombre de couleurs utilisées : {nb_couleurs}")

    # Afficher la légende des couleurs DFS
    print(f"\n  Légende couleurs DFS :")
    for c in range(1, nb_couleurs + 1):
        sommets_c = [v for v in couleur if couleur[v] == c]
        print(f"    Couleur {c} ({couleur_dfs(c)}) : {len(sommets_c)} sommets")

    return couleur

# ──────────────────────────────────────────────
# 7. DÉTECTION DES CLIQUES ET SOUS-GRAPHES
# ──────────────────────────────────────────────

def detecter_cliques_sousgraphes(G):
    print("\nDétection des cliques et sous-graphes...")

    cliques      = []
    sous_graphes = []
    visites      = set()

    for v in G.nodes():
        if v not in visites:
            C = set([v]) | set(G.neighbors(v))
            k = len(C)

            aretes_C = sum(
                1 for u in C for w in C
                if u < w and G.has_edge(u, w)
            )
            aretes_possibles = k * (k - 1) // 2

            if aretes_C == aretes_possibles and k > 1:
                cliques.append(C)
            else:
                sous_graphes.append(C)

            visites.add(v)

    # Affichage cliques
    print(f"\n")
    print(f"LISTE DES CLIQUES ({len(cliques)} détectées)")

    for i, C in enumerate(cliques):
        k = len(C)
        print(f"  Clique {i+1} : sommets={sorted(C)}, taille={k}, arêtes={k*(k-1)//2}")

    # Affichage sous-graphes
    print(f"\n")
    print(f"LISTE DES SOUS-GRAPHES ({len(sous_graphes)} détectés)")
    
    for i, S in enumerate(sous_graphes):
        k = len(S)
        aretes_S = sum(
            1 for u in S for w in S
            if u < w and G.has_edge(u, w)
        )
        aretes_possibles = k * (k - 1) // 2
        densite = aretes_S / aretes_possibles if aretes_possibles > 0 else 0
        print(f"  Sous-graphe {i+1} : sommets={sorted(S)}, taille={k}, arêtes={aretes_S}, densité={densite:.2f}")

    return cliques, sous_graphes

# ──────────────────────────────────────────────
# 8. CLASSIFICATION PAR RÔLES
# ──────────────────────────────────────────────

def classifier_roles(G, cliques, sous_graphes):
    print("\nClassification des rôles...")
    roles_detectes = {}

    for C in cliques + sous_graphes:
        deg_max = max(G.degree(v) for v in C)
        for v in C:
            deg = G.degree(v)
            if deg == deg_max:
                roles_detectes[v] = "fournisseur"
            elif deg >= deg_max / 2:
                roles_detectes[v] = "dealer"
            elif deg >= 1:
                roles_detectes[v] = "consommateur"
            else:
                roles_detectes[v] = "neutre"

    for v in G.nodes():
        if v not in roles_detectes:
            roles_detectes[v] = "neutre"

    return roles_detectes

# ──────────────────────────────────────────────
# 9. ÉVALUATION
# ──────────────────────────────────────────────

def evaluer(roles_vrais, roles_detectes):
    correct = sum(1 for n in roles_vrais if roles_vrais[n] == roles_detectes[n])
    total   = len(roles_vrais)
    print(f"\n{'='*50}")
    print(f"ÉVALUATION DE LA DÉTECTION")
    print(f"{'='*50}")
    print(f"Nœuds correctement identifiés : {correct}/{total} ({correct/total*100:.1f}%)")

    par_cat = defaultdict(lambda: [0, 0])
    for n, role in roles_vrais.items():
        par_cat[role][1] += 1
        if roles_detectes[n] == role:
            par_cat[role][0] += 1

    for cat, (ok, tot) in sorted(par_cat.items()):
        print(f"  {cat:<15}: {ok}/{tot} ({ok/tot*100:.1f}%)")

# ──────────────────────────────────────────────
# 10. ANIMATION — COULEURS DFS
# ──────────────────────────────────────────────

def visualiser_anime(G, couleur_dfs_dict, titre="Réseau — Coloration DFS"):
    n_affiche = min(150, G.number_of_nodes())
    top_nodes = sorted(G.nodes(), key=lambda n: G.degree(n), reverse=True)[:n_affiche]
    H = G.subgraph(top_nodes).copy()
    nodes_list = list(H.nodes())
    edges_list = list(H.edges())

    pos = nx.spring_layout(H, seed=42, k=0.4)

    # Couleur finale = couleur DFS de chaque nœud
    couleurs_finales = {n: couleur_dfs(couleur_dfs_dict[n]) for n in nodes_list}

    tailles = [60 for _ in nodes_list]

    fig, ax = plt.subplots(figsize=(14, 10))
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#1a1a2e")
    ax.axis("off")

    # Légende couleurs DFS
    nb_couleurs = max(couleur_dfs_dict.values())
    patches = [
        mpatches.Patch(color=couleur_dfs(c), label=f"Couleur DFS {c}")
        for c in range(1, nb_couleurs + 1)
    ]
    ax.legend(
        handles=patches, loc="upper left",
        framealpha=0.2, facecolor="#222244",
        edgecolor="#555577", labelcolor="white",
        fontsize=8
    )
    ax.set_title(titre, color="white", fontsize=14, pad=14, fontweight="bold")

    couleurs_noeuds = ["#111111"] * len(nodes_list)
    couleurs_aretes = ["#111111"] * len(edges_list)

    node_collection = [None]
    edge_collection = [None]
    PAS = 5

    compteur_text = ax.text(
        0.99, 0.01, f"Colorés : 0 / {n_affiche}",
        transform=ax.transAxes,
        color="white", fontsize=10,
        ha="right", va="bottom"
    )

    def update(frame):
        if node_collection[0] is not None:
            node_collection[0].remove()
        if edge_collection[0] is not None:
            try:
                edge_collection[0].remove()
            except:
                for item in edge_collection[0]:
                    item.remove()

        debut = frame * PAS
        fin   = min(debut + PAS, len(nodes_list))

        for i in range(debut, fin):
            couleurs_noeuds[i] = couleurs_finales[nodes_list[i]]

        noeuds_reveles = set(
            nodes_list[i] for i in range(fin)
            if couleurs_noeuds[i] != "#111111"
        )
        for i, (u, v) in enumerate(edges_list):
            if u in noeuds_reveles and v in noeuds_reveles:
                couleurs_aretes[i] = "#555577"

        edge_collection[0] = nx.draw_networkx_edges(
            H, pos, ax=ax,
            edgelist=edges_list,
            edge_color=couleurs_aretes,
            alpha=0.5,
            arrows=False,
            width=0.8
        )

        node_collection[0] = nx.draw_networkx_nodes(
            H, pos, ax=ax,
            nodelist=nodes_list,
            node_color=couleurs_noeuds,
            node_size=tailles,
            alpha=0.92,
            linewidths=0.4,
            edgecolors="#ffffff"
        )

        colores = sum(1 for c in couleurs_noeuds if c != "#111111")
        compteur_text.set_text(f"Colorés : {colores} / {n_affiche}")
        return node_collection[0], compteur_text

    n_frames = (len(nodes_list) + PAS - 1) // PAS

    anim = animation.FuncAnimation(
        fig, update,
        frames=n_frames,
        interval=80,
        blit=False,
        repeat=False
    )

    plt.show()

# ──────────────────────────────────────────────
# 11. MAIN
# ──────────────────────────────────────────────

if __name__ == "__main__":

    N, P = saisir_parametres()

    roles_vrais, fournisseurs, dealers, consommateurs, neutres = generer_roles(N)

    G = construire_reseau(N, P)

    G = etiqueter_sommets(G)

    couleur = dfs_coloration(G)

    cliques, sous_graphes = detecter_cliques_sousgraphes(G)

    roles_detectes = classifier_roles(G, cliques, sous_graphes)

    evaluer(roles_vrais, roles_detectes)

    print("\nGénération de l'animation (couleurs DFS)...")
    visualiser_anime(G, couleur)

    print("\nTerminé.")

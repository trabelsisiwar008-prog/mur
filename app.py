import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

st.set_page_config(page_title="Mur de Soutènement ", layout="wide")

def calculer_tout(h_f, e_f, e_s, l_av, l_ar, q, phi, gamma, fc28, fe, L_mur):
    L_tot = l_av + e_f + l_ar 
    if L_tot <= 0: return None 
    
    H_tot = h_f + e_s
    ka = np.tan(np.radians(45 - phi/2))**2 
    
    p_t = gamma * h_f * ka
    p_q = q * ka
    M_u_fut = ((p_t * h_f / 2) * h_f/3 * 1.35) + ((p_q * h_f) * h_f/2 * 1.5)
    
    sigma1, sigma2 = 99.80, 8.38
    sigma_f_g = sigma1 - (sigma1 - sigma2) * (l_av / L_tot)
    sigma_f_d = sigma1 - (sigma1 - sigma2) * ((l_av + e_f) / L_tot)
    
    sig0_p = 0.7 * gamma + e_s * 25 
    M_els_av = ((sigma_f_g - sig0_p) * l_av**2 / 2) + ((sigma1 - sigma_f_g) * l_av**2 / 3)
    
    sig0_t = h_f * gamma + e_s * 25 
    M_els_ar = abs(((sigma_f_d - sig0_t) * l_ar**2 / 2) + ((sigma2 - sigma_f_d) * l_ar**2 / 3))

    d_f, d_s = e_f - 0.04, e_s - 0.04
    fcd = 0.85 * fc28 / 1.5
    
    mu_u = (M_u_fut / 1000) / (1.0 * d_f**2 * fcd) if d_f > 0 else 0
    z_u = 0.5 * d_f * (1 + np.sqrt(max(0, 1 - 2 * mu_u)))
    As_fut = (M_u_fut / 1000) / (z_u * (fe / 1.15)) * 10000 if z_u > 0 else 0
    As_av = (M_els_av / 1000) / (0.9 * d_s * 240) * 10000 if d_s > 0 else 0
    As_ar = (M_els_ar / 1000) / (0.9 * d_s * 240) * 10000 if d_s > 0 else 0

    return {
        "As_fut": As_fut, "As_av": As_av, "As_ar": As_ar, 
        "L_tot": L_tot, "H_tot": H_tot, "l_av": l_av, "l_ar": l_ar,
        "e_f": e_f, "h_f": h_f, "e_s": e_s, "vol": ((e_f*h_f)+(L_tot*e_s))*L_mur
    }

# --- INTERFACE ---
st.title("🧱 Mur de Soutènement - Calcul et Schéma de Ferraillage")

with st.sidebar:
    st.header("Saisie manuelle des données")
    
    h_f = st.number_input("Hauteur du fût (m)", min_value=0.1, step=0.1)
    e_f = st.number_input("Épaisseur du fût (m)", min_value=0.1, step=0.05)
    e_s = st.number_input("Épaisseur de la semelle (m)", min_value=0.1, step=0.05)
    l_av = st.number_input("Largeur Patin (m)", min_value=0.1, step=0.1)
    l_ar = st.number_input("Largeur Talon (m)", min_value=0.1, step=0.1)
    L_mur = st.number_input("Longueur du mur (m)", min_value=0.1, step=0.5)
    
    st.subheader("Propriétés du sol et du béton")
    q = st.number_input("Surcharge q (kN/m²)", min_value=0.0, step=1.0)
    phi = st.number_input("Angle de frottement φ (°)", min_value=0.0, max_value=90.0, step=1.0)
    gamma = st.number_input("Poids volumique du sol γ (kN/m³)", min_value=0.0, step=1.0)
    fc28 = st.number_input("Résistance béton fc28 (MPa)", min_value=0.0, step=1.0)
    fe = st.number_input("Limite élastique acier fe (MPa)", min_value=0.0, step=10.0)

# --- BOUTON DE CALCUL ---
if st.sidebar.button("Calculer"):
    res = calculer_tout(h_f, e_f, e_s, l_av, l_ar, q, phi, gamma, fc28, fe, L_mur)

    if res:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Acier Fût", f"{res['As_fut']:.2f} cm²/ml")
        c2.metric("Acier Patin", f"{res['As_av']:.2f} cm²/ml")
        c3.metric("Acier Talon", f"{res['As_ar']:.2f} cm²/ml")
        c4.metric("Volume Béton", f"{res['vol']:.2f} m³")
        
        fig, ax = plt.subplots(figsize=(10, 8))
        poly_points = [
            (0, 0), (res['L_tot'], 0), (res['L_tot'], res['e_s']), 
            (res['l_av'] + res['e_f'], res['e_s']), (res['l_av'] + res['e_f'], res['H_tot']),
            (res['l_av'], res['H_tot']), (res['l_av'], res['e_s']), (0, res['e_s'])
        ]
        mur = patches.Polygon(poly_points, closed=True, linewidth=2, edgecolor='black', facecolor='#F0F0F0')
        ax.add_patch(mur)
        
        x_acier_v = res['l_av'] + res['e_f'] - 0.04
        ax.plot([x_acier_v, x_acier_v], [res['e_s'], res['H_tot'] - 0.05], color='red', linewidth=3)
        ax.text(x_acier_v + 0.05, res['H_tot']/2, f"As = {res['As_fut']:.2f}", color='red', fontweight='bold')
        
        ax.plot([0.05, res['l_av'] + res['e_f']], [0.04, 0.04], color='green', linewidth=3)
        ax.text(0.1, 0.07, f"As = {res['As_av']:.2f}", color='green', fontsize=9)
        
        ax.plot([res['l_av'], res['L_tot'] - 0.05], [res['e_s'] - 0.04, res['e_s'] - 0.04], color='blue', linewidth=3)
        ax.text(res['l_av'] + 0.1, res['e_s'] - 0.12, f"As = {res['As_ar']:.2f}", color='blue', fontsize=9)
        
        for y in np.linspace(res['e_s'] + 0.2, res['H_tot'] - 0.2, 6):
            ax.plot(x_acier_v - 0.02, y, 'ko', markersize=4)
        
        ax.set_xlim(-0.5, res['L_tot'] + 1.0)
        ax.set_ylim(-0.5, res['H_tot'] + 0.5)
        ax.set_aspect('equal')
        plt.axis('off')
        
        st.pyplot(fig)
        st.success("✅ Schéma et calculs générés avec succès.")
    else:
        st.error("Calcul impossible : vérifiez les dimensions.")

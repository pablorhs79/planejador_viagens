import streamlit as st
import json
import os
import urllib.parse
import uuid

# Configuração da Página
st.set_page_config(page_title="Planejador Viagem - Férias 2026", page_icon="🚗", layout="wide")

SAVE_FILE = "simulacao_salva.json"
TANK_CAPACITY = 49.0

# Dados de Viagem Padrão (Originais)
INITIAL_ROUTES = [
    {'origin': 'Olinda/PE', 'destination': 'Bezerros/PE', 'distance': 123.0},
    {'origin': 'Bezerros/PE', 'destination': 'Santana do Ipanema/AL', 'distance': 235.0},
    {'origin': 'Santana do Ipanema/AL', 'destination': 'Hotel Pedra do Sino (Piranhas)', 'distance': 88.0},
    {'origin': 'Hotel Pedra do Sino', 'destination': 'Restaurante Karrancas', 'distance': 18.4},
    {'origin': 'Restaurante Karrancas', 'destination': 'Hotel Pedra do Sino', 'distance': 18.4},
    {'origin': 'Hotel Pedra do Sino', 'destination': 'Casa Rota do Cangaço', 'distance': 4.0},
    {'origin': 'Casa Rota do Cangaço', 'destination': 'Hotel Pedra do Sino', 'distance': 4.0},
    {'origin': 'Hotel Pedra do Sino', 'destination': 'Usina Hidrelétrica de Xingó', 'distance': 8.3},
    {'origin': 'Usina Hidrelétrica de Xingó', 'destination': 'Hotel Pedra do Sino', 'distance': 8.3},
    {'origin': 'Hotel Pedra do Sino', 'destination': 'Arapiraca/AL', 'distance': 145.0},
    {'origin': 'Arapiraca/AL', 'destination': 'Hotel Sete Coqueiros (Maceió)', 'distance': 129.0},
    {'origin': 'Hotel Sete Coqueiros', 'destination': 'Bezerros/PE', 'distance': 243.0}
]

def load_data():
    """Carrega simulações salvas localmente para persistir entre sessões."""
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                data = json.load(f)
                
                # Garante que cada rota possua um identificador único
                if "routes" in data:
                    for route in data["routes"]:
                        if "id" not in route:
                            route["id"] = str(uuid.uuid4())
                        if "custom_map_url" not in route:
                            route["custom_map_url"] = ""
                
                # Inicializa estrutura do abastecimento inicial de partida se ausente
                if "init_refuel" not in data:
                    data["init_refuel"] = {
                        "liters": 0.0,
                        "type": "comum",
                        "price": 5.80,
                        "completed": True,
                        "final_level": 49.0
                    }
                return data
        except:
            pass
    
    # Caso não exista arquivo salvo, inicializa dados padrão
    default_routes_with_id = [
        {**route, 'id': str(uuid.uuid4()), 'custom_map_url': ''} for route in INITIAL_ROUTES
    ]
    return {
        "refuels": {}, 
        "row_cons": {}, 
        "routes": default_routes_with_id,
        "init_refuel": {
            "liters": 0.0,
            "type": "comum",
            "price": 5.80,
            "completed": True,
            "final_level": 49.0
        }
    }

def save_data():
    """Guarda a simulação atual em um arquivo JSON local."""
    data = {
        "refuels": st.session_state.refuels,
        "row_cons": st.session_state.row_cons,
        "routes": st.session_state.routes,
        "init_refuel": st.session_state.init_refuel
    }
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f)
    st.success("Simulação guardada com sucesso!")

# --- CALLBACKS DE ALTERAÇÃO DE ESTADO (PREVINEM EXCEÇÕES) ---

def handle_action_change(idx, r_id):
    """Callback seguro para tratar a adição de trajetos antes de renderizar a tela."""
    action_key = f"action_{r_id}"
    selected_action = st.session_state.get(action_key, "👁️ Visualizar")
    
    if selected_action == "➕ Adicionar abaixo":
        new_route_id = str(uuid.uuid4())
        new_route = {
            'id': new_route_id,
            'origin': st.session_state.routes[idx]['destination'],
            'destination': 'Novo Destino',
            'distance': 0.0,
            'custom_map_url': ''
        }
        st.session_state.routes.insert(idx + 1, new_route)
        st.session_state[f"action_{new_route_id}"] = "✏️ Alterar"
        st.session_state[action_key] = "👁️ Visualizar"

def save_route_changes(idx, r_id):
    """Callback seguro para gravar modificações do trajeto."""
    orig_key = f"edit_orig_{r_id}"
    dest_key = f"edit_dest_{r_id}"
    dist_key = f"edit_dist_{r_id}"
    map_key = f"edit_map_{r_id}"
    
    if orig_key in st.session_state:
        st.session_state.routes[idx]['origin'] = st.session_state[orig_key]
    if dest_key in st.session_state:
        st.session_state.routes[idx]['destination'] = st.session_state[dest_key]
    if dist_key in st.session_state:
        st.session_state.routes[idx]['distance'] = st.session_state[dist_key]
    if map_key in st.session_state:
        st.session_state.routes[idx]['custom_map_url'] = st.session_state[map_key]
        
    st.session_state[f"action_{r_id}"] = "👁️ Visualizar"

def fill_tank_callback(route_id, space):
    """Callback seguro para o botão de completar o tanque em paradas intermediárias."""
    st.session_state[f"liters_{route_id}"] = round(space, 1)

def fill_initial_tank_callback(space):
    """Callback seguro para o botão de completar o tanque de partida."""
    st.session_state["init_ref_liters"] = round(space, 1)


# --- INICIALIZAÇÃO DOS ESTADOS ---
saved = load_data()
if 'refuels' not in st.session_state: st.session_state.refuels = saved.get("refuels", {})
if 'row_cons' not in st.session_state: st.session_state.row_cons = saved.get("row_cons", {})
if 'routes' not in st.session_state: st.session_state.routes = saved.get("routes", [])
if 'init_refuel' not in st.session_state: st.session_state.init_refuel = saved.get("init_refuel", {
    "liters": 0.0, "type": "comum", "price": 5.80, "completed": True, "final_level": 49.0
})

st.title("🚗 Planejador de Viagem - Férias 2026")

# Painel Superior de Ações
col1, col2 = st.columns(2)
with col1:
    if st.button("💾 Guardar Simulação"): 
        save_data()
with col2:
    if st.button("🔄 Resetar Tudo"):
        st.session_state.routes = [{**route, 'id': str(uuid.uuid4()), 'custom_map_url': ''} for route in INITIAL_ROUTES]
        st.session_state.row_cons = {}
        st.session_state.refuels = {}
        st.session_state.init_refuel = {
            "liters": 0.0, "type": "comum", "price": 5.80, "completed": True, "final_level": 49.0
        }
        
        keys_to_clear = [k for k in st.session_state.keys() if k.startswith("action_") or k.startswith("init_")]
        for k in keys_to_clear:
            del st.session_state[k]
            
        st.rerun()

st.markdown("---")

# Seção de Partida Inteligente (Dedução Reversa)
st.subheader("⛽ Abastecimento de Partida (Olinda/PE)")
st.info("💡 Insira quanto combustível você colocou na partida. O sistema calculará de forma reversa o combustível que você já tinha no tanque!")

partida_col1, partida_col2, partida_col3, partida_col4 = st.columns(4)

# Quantidade Abastecida na bomba
init_liters = partida_col1.number_input(
    "Quantidade Abastecida (L)",
    min_value=0.0,
    max_value=TANK_CAPACITY,
    value=float(st.session_state.init_refuel.get("liters", 0.0)),
    step=0.1,
    key="init_ref_liters"
)

# Tipo de combustível e Preço pago
init_type = partida_col2.selectbox(
    "Combustível de Partida",
    ["comum", "aditivada", "podium"],
    index=["comum", "aditivada", "podium"].index(st.session_state.init_refuel.get("type", "comum")),
    key="init_ref_type",
    format_func=lambda x: {"comum": "⛽ Gasolina Comum", "aditivada": "✨ Gasolina Aditivada", "podium": "🏎️ Gasolina Podium"}[x]
)

init_price = partida_col3.number_input(
    "Preço por Litro (R$)",
    min_value=0.0,
    value=float(st.session_state.init_refuel.get("price", 5.80)),
    step=0.01,
    key="init_ref_price"
)

# Estado final do tanque após o abastecimento
init_completed = partida_col4.checkbox(
    "Completou o Tanque (49L)?",
    value=bool(st.session_state.init_refuel.get("completed", True)),
    key="init_ref_completed"
)

# Se não completou, permite definir o nível final alcançado
if not init_completed:
    init_final_level = partida_col4.number_input(
        "Nível Final do Tanque (L)",
        min_value=init_liters,
        max_value=TANK_CAPACITY,
        value=float(st.session_state.init_refuel.get("final_level", 49.0)),
        step=1.0,
        key="init_ref_final_level"
    )
else:
    init_final_level = TANK_CAPACITY

# Lógica de Dedução Reversa
tank_before_refuel = max(0.0, init_final_level - init_liters)
current_tank = init_final_level

# Sincroniza dados com o estado da sessão
st.session_state.init_refuel = {
    "liters": init_liters,
    "type": init_type,
    "price": init_price,
    "completed": init_completed,
    "final_level": init_final_level
}

# Painel Informativo da Partida
p_inf1, p_inf2, p_inf3 = st.columns(3)
p_inf1.metric("Tanque Antes de Abastecer", f"{tank_before_refuel:.1f} L", help="Calculado de forma reversa com base no abastecido")
p_inf2.metric("Total Abastecido na Partida", f"{init_liters:.1f} L")
p_inf3.metric("Tanque ao Iniciar Viagem", f"{current_tank:.1f} L")

st.markdown("---")

# Cabeçalhos da Tabela
head = st.columns([3.5, 1, 1, 1, 1, 1, 1.5])
head[0].write("**Trajeto**")
head[1].write("**Distância**")
head[2].write("**Média (km/L)**")
head[3].write("**Consumo**")
head[4].write("**Tanque Final**")
head[5].write("**Abastecimento**")
head[6].write("**Gerenciar Trajeto**")

total_consumed = 0.0
total_distance = 0.0

# Dicionários para somatório real de despesas
exact_spent = {"comum": 0.0, "aditivada": 0.0, "podium": 0.0}
exact_liters = {"comum": 0.0, "aditivada": 0.0, "podium": 0.0}

# Registra os custos do abastecimento inicial de partida no cálculo geral
exact_spent[init_type] += init_liters * init_price
exact_liters[init_type] += init_liters

# Loop dinâmico pelas rotas salvas em cache de sessão
for i, route in enumerate(st.session_state.routes):
    route_id = route['id']
    
    # Se houve abastecimento marcado no trecho anterior, reabastece o tanque no início deste trecho
    if i > 0:
        prev_route_id = st.session_state.routes[i-1]['id']
        prev_refuel = st.session_state.refuels.get(prev_route_id, {})
        if prev_refuel.get("active", False):
            liters_added = float(prev_refuel.get("liters", 0.0))
            current_tank = min(TANK_CAPACITY, current_tank + liters_added)
            
            # Acumula gastos reais
            fuel_type = prev_refuel.get("type", "comum")
            price_per_liter = float(prev_refuel.get("price", 5.80))
            exact_spent[fuel_type] += liters_added * price_per_liter
            exact_liters[fuel_type] += liters_added

    cols = st.columns([3.5, 1, 1, 1, 1, 1, 1.5])
    
    # URL do Google Maps (Personalizado ou Padrão)
    custom_url = route.get('custom_map_url', '').strip()
    if custom_url.startswith("http"):
        map_url = custom_url
    else:
        map_url = f"https://www.google.com/maps/dir/?api=1&travelmode=driving&origin={urllib.parse.quote(route['origin'])}&destination={urllib.parse.quote(route['destination'])}"
    
    action_key = f"action_{route_id}"
    if action_key not in st.session_state:
        st.session_state[action_key] = "👁️ Visualizar"
    
    action = cols[6].selectbox(
        "Ação", 
        ["👁️ Visualizar", "✏️ Alterar", "➕ Adicionar abaixo", "❌ Remover"], 
        key=action_key, 
        label_visibility="collapsed",
        on_change=handle_action_change,
        args=(i, route_id)
    )
    
    # Modo de Edição Alinhado
    if action == "✏️ Alterar":
        col_origin, col_dest, col_map, col_save = cols[0].columns([2.8, 2.8, 3.4, 1.0])
        new_origin = col_origin.text_input("Origem", value=route['origin'], key=f"edit_orig_{route_id}", label_visibility="collapsed")
        new_dest = col_dest.text_input("Destino", value=route['destination'], key=f"edit_dest_{route_id}", label_visibility="collapsed")
        new_map = col_map.text_input("URL do Maps", value=route.get('custom_map_url', ''), key=f"edit_map_{route_id}", placeholder="URL do Maps (Opcional)", label_visibility="collapsed")
        new_dist = cols[1].number_input("Distância", value=float(route['distance']), key=f"edit_dist_{route_id}", step=1.0, label_visibility="collapsed")
        
        col_save.button(
            "💾", 
            key=f"save_{route_id}", 
            use_container_width=True,
            on_click=save_route_changes,
            args=(i, route_id)
        )
    else:
        cols[0].markdown(f"Saindo de **{route['origin']}** até **{route['destination']}** [📍]({map_url})")
        cols[1].write(f"{route['distance']:.1f} km")

    # Ação de Remoção
    if action == "❌ Remover":
        if cols[0].button("⚠️ Confirmar Exclusão?", key=f"conf_del_{route_id}", use_container_width=True):
            st.session_state.routes.pop(i)
            st.session_state.refuels.pop(route_id, None)
            st.session_state.row_cons.pop(route_id, None)
            st.session_state.pop(action_key, None)
            st.rerun()

    # Consumo
    cons = cols[2].number_input(
        "Média", 
        value=float(st.session_state.row_cons.get(route_id, 15.0)), 
        key=f"inp_{route_id}", 
        label_visibility="collapsed"
    )
    st.session_state.row_cons[route_id] = cons
    
    consumed = route['distance'] / cons if cons > 0 else 0
    total_consumed += consumed
    total_distance += route['distance']
    current_tank -= consumed
    
    cols[3].write(f"{consumed:.1f} L")
    
    # Nível do tanque na célula
    if current_tank < 0: 
        cols[4].error(f"{current_tank:.1f} L (Secou!)")
    elif current_tank <= 8.0: 
        cols[4].warning(f"{current_tank:.1f} L")
    else: 
        cols[4].success(f"{current_tank:.1f} L")
    
    refuel_info = st.session_state.refuels.get(route_id, {"active": False, "type": "comum", "price": 5.80, "liters": 0.0})
    is_active = refuel_info.get("active", False)
    
    btn_label = "✅ Ativo" if is_active else "⛽ Abastecer"
    if cols[5].button(btn_label, key=f"btn_{route_id}", use_container_width=True):
        if not is_active:
            st.session_state.refuels[route_id] = {"active": True, "type": "comum", "price": 5.80, "liters": 0.0}
        else:
            st.session_state.refuels[route_id] = {"active": False, "type": "comum", "price": 5.80, "liters": 0.0}
        st.rerun()

    # Configuração detalhada do abastecimento do trecho
    if is_active:
        with st.container():
            st.markdown(f"**ℹ️ Configurar Abastecimento em {route['destination']}**")
            ref_col1, ref_col2, ref_col3, ref_col4 = st.columns([1.5, 1, 1, 1])
            
            fuel_type = ref_col1.selectbox(
                "Tipo de Combustível",
                ["comum", "aditivada", "podium"],
                index=["comum", "aditivada", "podium"].index(refuel_info.get("type", "comum")),
                key=f"type_{route_id}",
                format_func=lambda x: {"comum": "⛽ Gasolina Comum", "aditivada": "✨ Gasolina Aditivada", "podium": "🏎️ Gasolina Podium"}[x]
            )
            
            price = ref_col2.number_input(
                "Preço por Litro (R$)",
                min_value=0.0,
                value=float(refuel_info.get("price", 5.80)),
                step=0.01,
                key=f"price_{route_id}"
            )
            
            space_left = max(0.0, TANK_CAPACITY - current_tank)
            
            liters = ref_col3.number_input(
                "Litragem Abastecida (L)",
                min_value=0.0,
                max_value=TANK_CAPACITY,
                value=float(refuel_info.get("liters", 0.0)),
                step=0.1,
                key=f"liters_{route_id}",
                help=f"Espaço vago no tanque: {space_left:.1f} L"
            )
            
            # Utiliza callback de forma estrita para evitar o crash de API de estado
            ref_col4.button(
                "⚡ Completar Tanque", 
                key=f"fill_{route_id}", 
                help=f"Inserir exatamente {space_left:.1f} Litros",
                on_click=fill_tank_callback,
                args=(route_id, space_left)
            )
                
            st.session_state.refuels[route_id] = {
                "active": True,
                "type": fuel_type,
                "price": price,
                "liters": liters
            }

# Processa o abastecimento do último trecho (caso exista) para o resumo final
if len(st.session_state.routes) > 0:
    last_route_id = st.session_state.routes[-1]['id']
    last_refuel = st.session_state.refuels.get(last_route_id, {})
    if last_refuel.get("active", False):
        liters_added = float(last_refuel.get("liters", 0.0))
        fuel_type = last_refuel.get("type", "comum")
        price_per_liter = float(last_refuel.get("price", 5.80))
        exact_spent[fuel_type] += liters_added * price_per_liter
        exact_liters[fuel_type] += liters_added

st.markdown("---")

# Resumo Financeiro Real
st.subheader("📊 Resumo Geral e Financeiro da Viagem")
r_col1, r_col2, r_col3, r_col4, r_col5 = st.columns(5)
r_col1.metric("Distância Total", f"{total_distance:.1f} km")
r_col2.metric("Consumo Total Estimado", f"{total_consumed:.1f} L")

total_paid = sum(exact_spent.values())
r_col3.metric("Custo em Comum", f"R$ {exact_spent['comum']:.2f}", f"{exact_liters['comum']:.1f} L")
r_col4.metric("Custo em Aditivada", f"R$ {exact_spent['aditivada']:.2f}", f"{exact_liters['aditivada']:.1f} L")
r_col5.metric("Custo em Podium", f"R$ {exact_spent['podium']:.2f}", f"{exact_liters['podium']:.1f} L")

st.info(f"💰 **Total Geral Investido em Abastecimento durante a viagem: R$ {total_paid:.2f}** (Volume total de entrada: {sum(exact_liters.values()):.1f} L)")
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
                
                if "routes" in data:
                    for route in data["routes"]:
                        if "id" not in route:
                            route["id"] = str(uuid.uuid4())
                        if "custom_map_url" not in route:
                            route["custom_map_url"] = ""
                
                # Migração de dados de abastecimento antigos
                if "refuels" in data:
                    migrated_refuels = {}
                    for k, v in data["refuels"].items():
                        if isinstance(v, bool):
                            migrated_refuels[k] = {
                                "active": v,
                                "type": "comum",
                                "price": 5.80,
                                "liters": 0.0
                            }
                        else:
                            migrated_refuels[k] = v
                    data["refuels"] = migrated_refuels
                
                return data
        except:
            pass
    
    default_routes_with_id = [
        {**route, 'id': str(uuid.uuid4()), 'custom_map_url': ''} for route in INITIAL_ROUTES
    ]
    return {
        "refuels": {}, 
        "row_cons": {}, 
        "routes": default_routes_with_id,
        "initial_tank_pre": {"liters": 10.0, "type": "comum", "price": 5.80},
        "initial_refuel": {"active": False, "type": "comum", "price": 5.80, "liters": 0.0}
    }

def save_data():
    """Guarda a simulação atual em um arquivo JSON local."""
    data = {
        "refuels": st.session_state.refuels,
        "row_cons": st.session_state.row_cons,
        "routes": st.session_state.routes,
        "initial_tank_pre": st.session_state.initial_tank_pre,
        "initial_refuel": st.session_state.initial_refuel
    }
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f)
    st.success("Simulação guardada com sucesso!")

def handle_action_change(idx, r_id):
    """Callback seguro disparado antes da renderização para tratar a adição de trajetos."""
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
    """Callback seguro disparado para gravar modificações de trajeto e reverter modo."""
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

saved = load_data()
if 'refuels' not in st.session_state: st.session_state.refuels = saved.get("refuels", {})
if 'row_cons' not in st.session_state: st.session_state.row_cons = saved.get("row_cons", {})
if 'routes' not in st.session_state: st.session_state.routes = saved.get("routes", [])
if 'initial_tank_pre' not in st.session_state: st.session_state.initial_tank_pre = saved.get("initial_tank_pre", {"liters": 10.0, "type": "comum", "price": 5.80})
if 'initial_refuel' not in st.session_state: st.session_state.initial_refuel = saved.get("initial_refuel", {"active": False, "type": "comum", "price": 5.80, "liters": 0.0})

st.title("🚗 Planejador de Viagem - Férias 2026")

col1, col2 = st.columns(2)
with col1:
    if st.button("💾 Guardar Simulação"): 
        save_data()
with col2:
    if st.button("🔄 Resetar Tudo"):
        st.session_state.routes = [{**route, 'id': str(uuid.uuid4()), 'custom_map_url': ''} for route in INITIAL_ROUTES]
        st.session_state.row_cons = {}
        st.session_state.refuels = {}
        st.session_state.initial_tank_pre = {"liters": 10.0, "type": "comum", "price": 5.80}
        st.session_state.initial_refuel = {"active": False, "type": "comum", "price": 5.80, "liters": 0.0}
        
        keys_to_clear = [k for k in st.session_state.keys() if k.startswith("action_")]
        for k in keys_to_clear:
            del st.session_state[k]
            
        st.rerun()

st.markdown("---")

st.subheader("⛽ Partida em Olinda/PE (Configuração de Combustível Inicial)")

col_pre, col_refuel = st.columns(2)

with col_pre:
    st.markdown("##### 1. Combustível que já estava no Tanque")
    pre_liters = st.number_input(
        "Quantidade Existente no Tanque (L):",
        min_value=0.0,
        max_value=TANK_CAPACITY,
        value=float(st.session_state.initial_tank_pre.get("liters", 10.0)),
        step=1.0,
        key="pre_liters_input",
        help="Quantidade de combustível que o veículo já possui guardado."
    )
    pre_type = st.selectbox(
        "Tipo de Combustível Existente:",
        ["comum", "aditivada", "podium"],
        index=["comum", "aditivada", "podium"].index(st.session_state.initial_tank_pre.get("type", "comum")),
        key="pre_type_input",
        format_func=lambda x: {"comum": "⛽ Gasolina Comum", "aditivada": "✨ Gasolina Aditivada", "podium": "🏎️ Gasolina Podium"}[x]
    )
    pre_price = st.number_input(
        "Preço estimado pago por Litro (R$):",
        min_value=0.0,
        value=float(st.session_state.initial_tank_pre.get("price", 5.80)),
        step=0.01,
        key="pre_price_input",
        help="Valor estimado para integrar corretamente os custos totais da viagem."
    )
    st.session_state.initial_tank_pre = {
        "liters": pre_liters,
        "type": pre_type,
        "price": pre_price
    }

with col_refuel:
    st.markdown("##### 2. Abastecimento na Partida (Posto Olinda)")
    ref_active = st.session_state.initial_refuel.get("active", False)
    btn_partida_label = "✅ Abastecimento Ativado" if ref_active else "⛽ Registrar Abastecimento de Partida"
    
    if st.button(btn_partida_label, key="btn_initial_refuel", use_container_width=True):
        st.session_state.initial_refuel["active"] = not ref_active
        st.rerun()
        
    if st.session_state.initial_refuel.get("active", False):
        init_fuel_type = st.selectbox(
            "Tipo de Combustível de Partida:",
            ["comum", "aditivada", "podium"],
            index=["comum", "aditivada", "podium"].index(st.session_state.initial_refuel.get("type", "comum")),
            key="init_ref_type",
            format_func=lambda x: {"comum": "⛽ Gasolina Comum", "aditivada": "✨ Gasolina Aditivada", "podium": "🏎️ Gasolina Podium"}[x]
        )
        init_price = st.number_input(
            "Preço do Litro na Partida (R$):",
            min_value=0.0,
            value=float(st.session_state.initial_refuel.get("price", 5.80)),
            step=0.01,
            key="init_ref_price"
        )
        
        space_left = max(0.0, TANK_CAPACITY - pre_liters)
        
        init_liters = st.number_input(
            "Quantidade Adicionada (L):",
            min_value=0.0,
            max_value=space_left,
            value=min(float(st.session_state.initial_refuel.get("liters", 0.0)), space_left),
            step=0.1,
            key="init_ref_liters",
            help=f"Espaço disponível restante no tanque: {space_left:.1f} L"
        )
        
        if st.button("⚡ Completar Tanque de Partida", key="fill_initial", help=f"Inserir exatamente {space_left:.1f} Litros"):
            st.session_state["init_ref_liters"] = round(space_left, 1)
            st.rerun()
            
        st.session_state.initial_refuel = {
            "active": True,
            "type": init_fuel_type,
            "price": init_price,
            "liters": init_liters
        }
    else:
        st.info("Nenhum abastecimento de partida ativado. O carro sairá apenas com o combustível existente.")
        st.session_state.initial_refuel["active"] = False

st.markdown("---")

head = st.columns([3.5, 1, 1, 1, 1, 1, 1.5])
head[0].write("**Trajeto**")
head[1].write("**Distância**")
head[2].write("**Média (km/L)**")
head[3].write("**Consumo**")
head[4].write("**Tanque Final**")
head[5].write("**Abastecimento**")
head[6].write("**Gerenciar Trajeto**")

current_tank = float(st.session_state.initial_tank_pre.get("liters", 10.0))
total_consumed = 0.0
total_distance = 0.0

exact_spent = {"comum": 0.0, "aditivada": 0.0, "podium": 0.0}
exact_liters = {"comum": 0.0, "aditivada": 0.0, "podium": 0.0}

# Registra os dados do combustível pré-existente
pre_type = st.session_state.initial_tank_pre.get("type", "comum")
pre_liters = float(st.session_state.initial_tank_pre.get("liters", 0.0))
pre_price = float(st.session_state.initial_tank_pre.get("price", 5.80))
exact_spent[pre_type] += pre_liters * pre_price
exact_liters[pre_type] += pre_liters

# Registra o abastecimento inicial na partida, se ativo
if st.session_state.initial_refuel.get("active", False):
    init_liters = float(st.session_state.initial_refuel.get("liters", 0.0))
    current_tank = min(TANK_CAPACITY, current_tank + init_liters)
    
    init_type = st.session_state.initial_refuel.get("type", "comum")
    init_price = float(st.session_state.initial_refuel.get("price", 5.80))
    exact_spent[init_type] += init_liters * init_price
    exact_liters[init_type] += init_liters

# Loop dinâmico pelas rotas salvas em cache de sessão
for i, route in enumerate(st.session_state.routes):
    route_id = route['id']
    
    # Se houve abastecimento marcado no trecho anterior, adiciona o combustível no início deste trecho
    if i > 0:
        prev_route_id = st.session_state.routes[i-1]['id']
        prev_refuel = st.session_state.refuels.get(prev_route_id, {})
        if prev_refuel.get("active", False):
            liters_added = float(prev_refuel.get("liters", 0.0))
            current_tank = min(TANK_CAPACITY, current_tank + liters_added)
            
            fuel_type = prev_refuel.get("type", "comum")
            price_per_liter = float(prev_refuel.get("price", 5.80))
            exact_spent[fuel_type] += liters_added * price_per_liter
            exact_liters[fuel_type] += liters_added

    cols = st.columns([3.5, 1, 1, 1, 1, 1, 1.5])
    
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
    
    if action == "✏️ Alterar":
        col_origin, col_dest, col_map, col_save = cols[0].columns([2.8, 2.8, 3.4, 1.0])
        new_origin = col_origin.text_input("Origem", value=route['origin'], key=f"edit_orig_{route_id}", label_visibility="collapsed")
        new_dest = col_dest.text_input("Destino", value=route['destination'], key=f"edit_dest_{route_id}", label_visibility="collapsed")
        new_map = col_map.text_input("URL do Maps", value=route.get('custom_map_url', ''), key=f"edit_map_{route_id}", placeholder="URL do Maps (Opcional)", label_visibility="collapsed")
        
        new_dist = cols[1].number_input("Distância (km)", value=float(route['distance']), key=f"edit_dist_{route_id}", step=1.0, label_visibility="collapsed")
        
        col_save.button(
            "💾", 
            key=f"save_{route_id}", 
            help="Confirmar e fechar edição", 
            use_container_width=True,
            on_click=save_route_changes,
            args=(i, route_id)
        )
    else:
        cols[0].markdown(f"Saindo de **{route['origin']}** até **{route['destination']}** [📍]({map_url})")
        cols[1].write(f"{route['distance']:.1f} km")

    if action == "❌ Remover":
        if cols[0].button("⚠️ Confirmar Exclusão?", key=f"conf_del_{route_id}", use_container_width=True):
            st.session_state.routes.pop(i)
            st.session_state.refuels.pop(route_id, None)
            st.session_state.row_cons.pop(route_id, None)
            st.session_state.pop(action_key, None)
            st.rerun()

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
            
            if ref_col4.button("⚡ Completar Tanque", key=f"fill_{route_id}", help=f"Inserir exatamente {space_left:.1f} Litros"):
                st.session_state[f"liters_{route_id}"] = round(space_left, 1)
                st.rerun()
                
            st.session_state.refuels[route_id] = {
                "active": True,
                "type": fuel_type,
                "price": price,
                "liters": liters
            }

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

st.subheader("📊 Resumo Geral e Financeiro da Viagem")
r_col1, r_col2, r_col3, r_col4, r_col5 = st.columns(5)
r_col1.metric("Distância Total", f"{total_distance:.1f} km")
r_col2.metric("Consumo Estimado", f"{total_consumed:.1f} L")

total_paid = sum(exact_spent.values())
r_col3.metric("Custo em Comum", f"R$ {exact_spent['comum']:.2f}", f"{exact_liters['comum']:.1f} L")
r_col4.metric("Custo em Aditivada", f"R$ {exact_spent['aditivada']:.2f}", f"{exact_liters['aditivada']:.1f} L")
r_col5.metric("Custo em Podium", f"R$ {exact_spent['podium']:.2f}", f"{exact_liters['podium']:.1f} L")

st.info(f"💰 **Total Geral Investido em Abastecimento durante a viagem: R$ {total_paid:.2f}** (Volume total de entrada: {sum(exact_liters.values()):.1f} L)")
import streamlit as st
import json
import os
import urllib.parse
import uuid

# Configuração da Página
st.set_page_config(page_title="Planejador Viagem - Férias 2026", page_icon="🚗", layout="wide")

SAVE_FILE = "simulacao_salva.json"
TANK_CAPACITY = 49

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
                # Garante que cada rota possua um identificador persistente e chaves de mapa personalizado
                if "routes" in data:
                    for route in data["routes"]:
                        if "id" not in route:
                            route["id"] = str(uuid.uuid4())
                        if "custom_map_url" not in route:
                            route["custom_map_url"] = ""
                return data
        except:
            pass
    
    # Caso não exista arquivo salvo, inicializa com a lista padrão
    default_routes_with_id = [
        {**route, 'id': str(uuid.uuid4()), 'custom_map_url': ''} for route in INITIAL_ROUTES
    ]
    return {
        "refuels": {}, 
        "row_cons": {}, 
        "prices": {"comum": 5.80, "aditivada": 6.00, "podium": 7.50},
        "routes": default_routes_with_id
    }

def save_data():
    """Guarda a simulação atual em um arquivo JSON local."""
    data = {
        "refuels": st.session_state.refuels,
        "row_cons": st.session_state.row_cons,
        "prices": st.session_state.prices,
        "routes": st.session_state.routes
    }
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f)
    st.success("Simulação guardada com sucesso!")

def handle_action_change(idx, r_id):
    """Callback seguro disparado antes da renderização para tratar a adição de trajetos."""
    action_key = f"action_{r_id}"
    selected_action = st.session_state.get(action_key, "👁️ Visualizar")
    
    if selected_action == "➕ Adicionar abaixo":
        # Cria uma rota conectada usando o ponto final atual como partida
        new_route_id = str(uuid.uuid4())
        new_route = {
            'id': new_route_id,
            'origin': st.session_state.routes[idx]['destination'],
            'destination': 'Novo Destino',
            'distance': 0.0,
            'custom_map_url': ''
        }
        # Insere a nova rota logo abaixo da atual
        st.session_state.routes.insert(idx + 1, new_route)
        
        # Define os estados futuros com segurança (antes do desenho dos novos componentes)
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
        
    # Reverte o seletor com segurança antes de desenhar os componentes
    st.session_state[f"action_{r_id}"] = "👁️ Visualizar"

saved = load_data()
if 'refuels' not in st.session_state: st.session_state.refuels = saved.get("refuels", {})
if 'row_cons' not in st.session_state: st.session_state.row_cons = saved.get("row_cons", {})
if 'prices' not in st.session_state: st.session_state.prices = saved.get("prices", {"comum": 5.80, "aditivada": 6.00, "podium": 7.50})
if 'routes' not in st.session_state: st.session_state.routes = saved.get("routes", [])

st.title("🚗 Planejador de Viagem - Férias 2026")

col1, col2 = st.columns(2)
with col1:
    if st.button("💾 Guardar Simulação"): 
        save_data()
with col2:
    if st.button("🔄 Resetar Tudo"):
        # Reseta para a lista padrão inicial e remove as chaves órfãs de estado
        st.session_state.routes = [{**route, 'id': str(uuid.uuid4()), 'custom_map_url': ''} for route in INITIAL_ROUTES]
        st.session_state.row_cons = {}
        st.session_state.refuels = {}
        
        # Limpa estados de ações para evitar vazamentos de memória na UI
        keys_to_clear = [k for k in st.session_state.keys() if k.startswith("action_")]
        for k in keys_to_clear:
            del st.session_state[k]
            
        st.rerun()

st.markdown("---")

st.subheader("💰 Previsão de Gastos (Preço por Litro)")
p_col1, p_col2, p_col3 = st.columns(3)
st.session_state.prices["comum"] = p_col1.number_input("Gasolina Comum (R$)", value=st.session_state.prices["comum"], step=0.01)
st.session_state.prices["aditivada"] = p_col2.number_input("Gasolina Aditivada (R$)", value=st.session_state.prices["aditivada"], step=0.01)
st.session_state.prices["podium"] = p_col3.number_input("Gasolina Podium (R$)", value=st.session_state.prices["podium"], step=0.01)

st.markdown("---")

# Cabeçalhos da Tabela
head = st.columns([3.5, 1, 1, 1, 1, 1, 1.5])
head[0].write("**Trajeto**")
head[1].write("**Distância**")
head[2].write("**Média (km/L)**")
head[3].write("**Consumo**")
head[4].write("**Tanque**")
head[5].write("**Abastecimento**")
head[6].write("**Gerenciar Trajeto**")

current_tank = TANK_CAPACITY
total_consumed = 0
total_distance = 0.0

# Loop dinâmico pelas rotas salvas em cache de sessão
for i, route in enumerate(st.session_state.routes):
    route_id = route['id']
    
    # Se houve abastecimento marcado no trecho anterior, reabastece o tanque para 49L para este trecho
    if i > 0 and st.session_state.refuels.get(st.session_state.routes[i-1]['id'], False):
        current_tank = TANK_CAPACITY

    # Criação das colunas da tabela
    cols = st.columns([3.5, 1, 1, 1, 1, 1, 1.5])
    
    # Gerador de link de mapas baseado no link personalizado (se houver) ou de forma estrita na Origem e Destino
    custom_url = route.get('custom_map_url', '').strip()
    if custom_url.startswith("http"):
        map_url = custom_url
    else:
        map_url = f"https://www.google.com/maps/dir/?api=1&travelmode=driving&origin={urllib.parse.quote(route['origin'])}&destination={urllib.parse.quote(route['destination'])}"
    
    # Garante inicialização prévia da chave do selectbox para evitar incompatibilidades de UI
    action_key = f"action_{route_id}"
    if action_key not in st.session_state:
        st.session_state[action_key] = "👁️ Visualizar"
    
    # Gerenciador de ações por linha utilizando callback para operações de inserção segura
    action = cols[6].selectbox(
        "Ação", 
        ["👁️ Visualizar", "✏️ Alterar", "➕ Adicionar abaixo", "❌ Remover"], 
        key=action_key, 
        label_visibility="collapsed",
        on_change=handle_action_change,
        args=(i, route_id)
    )
    
    # Se estiver no modo "Alterar", exibe inputs alinhados e sem labels salientes
    if action == "✏️ Alterar":
        # Divide a coluna de trajetos em 4 subcolunas (Origem, Destino, URL Personalizada e Botão de Confirmar)
        col_origin, col_dest, col_map, col_save = cols[0].columns([2.8, 2.8, 3.4, 1.0])
        new_origin = col_origin.text_input("Origem", value=route['origin'], key=f"edit_orig_{route_id}", label_visibility="collapsed")
        new_dest = col_dest.text_input("Destino", value=route['destination'], key=f"edit_dest_{route_id}", label_visibility="collapsed")
        new_map = col_map.text_input("URL do Maps", value=route.get('custom_map_url', ''), key=f"edit_map_{route_id}", placeholder="URL do Maps (Opcional)", label_visibility="collapsed")
        
        # Distância sem label para manter alinhado
        new_dist = cols[1].number_input("Distância (km)", value=float(route['distance']), key=f"edit_dist_{route_id}", step=1.0, label_visibility="collapsed")
        
        # Botão de confirmação de alteração direto na linha editada
        col_save.button(
            "💾", 
            key=f"save_{route_id}", 
            help="Confirmar e fechar edição", 
            use_container_width=True,
            on_click=save_route_changes,
            args=(i, route_id)
        )
    else:
        # Modo de visualização tradicional (Saindo de... até...)
        cols[0].markdown(f"Saindo de **{route['origin']}** até **{route['destination']}** [📍]({map_url})")
        cols[1].write(f"{route['distance']:.1f} km")

    # Tratamento de ações estruturais adicionais
    if action == "❌ Remover":
        # Caixa de confirmação de exclusão protegida contra cliques errôneos
        if cols[0].button("⚠️ Confirmar Exclusão?", key=f"conf_del_{route_id}", use_container_width=True):
            st.session_state.routes.pop(i)
            st.session_state.refuels.pop(route_id, None)
            st.session_state.row_cons.pop(route_id, None)
            st.session_state.pop(action_key, None) # Remove a chave de estado do widget deletado
            st.rerun()

    # Input do consumo para o trajeto atual (padrão inicial de 15.0 se não definido)
    cons = cols[2].number_input(
        "Média", 
        value=float(st.session_state.row_cons.get(route_id, 15.0)), 
        key=f"inp_{route_id}", 
        label_visibility="collapsed"
    )
    st.session_state.row_cons[route_id] = cons
    
    # Cálculo de consumo de combustível e somatórios
    consumed = route['distance'] / cons if cons > 0 else 0
    total_consumed += consumed
    total_distance += route['distance']
    current_tank -= consumed
    
    # Exibição dos litros consumidos no trecho
    cols[3].write(f"{consumed:.1f} L")
    
    # Exibição do nível do tanque com alertas de cor
    if current_tank < 0: 
        cols[4].error(f"{current_tank:.1f} L")
    elif current_tank <= 8: 
        cols[4].warning(f"{current_tank:.1f} L")
    else: 
        cols[4].success(f"{current_tank:.1f} L")
    
    # Botão de reabastecimento
    btn_label = "✅ Cheio" if st.session_state.refuels.get(route_id, False) else "⛽ Abastecer"
    if cols[5].button(btn_label, key=f"btn_{route_id}"):
        st.session_state.refuels[route_id] = not st.session_state.refuels.get(route_id, False)
        st.rerun()

st.markdown("---")

# Resumo Financeiro e de Viagem
st.subheader("📊 Resumo Geral e Financeiro")
r_col1, r_col2, r_col3, r_col4, r_col5 = st.columns(5)
r_col1.metric("Distância Total", f"{total_distance:.1f} km")
r_col2.metric("Consumo Total", f"{total_consumed:.1f} L")
r_col3.metric("Custo Total (Comum)", f"R$ {total_consumed * st.session_state.prices['comum']:.2f}")
r_col4.metric("Custo Total (Aditivada)", f"R$ {total_consumed * st.session_state.prices['aditivada']:.2f}")
r_col5.metric("Custo Total (Podium)", f"R$ {total_consumed * st.session_state.prices['podium']:.2f}")
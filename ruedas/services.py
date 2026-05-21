from dataclasses import dataclass, field

EMPRESAS = ["Empresa1", "Empresa2", "Empresa3", "Empresa4"]
TIPOS = ["T", "H", "V", "W"]
DEFAULT_PRECIOS = {
    "Empresa1": {"T": 20, "H": 30, "V": 20, "W": 40},
    "Empresa2": {"T": 50, "H": 50, "V": 40, "W": 50},
    "Empresa3": {"T": 60, "H": 55, "V": 50, "W": 60},
    "Empresa4": {"T": 100, "H": 80, "V": 60, "W": 70},
}


@dataclass
class Nodo:
    datos: tuple
    padre: "Nodo | None" = None
    hijos: list = field(default_factory=list)
    costo: int = 0

    def get_datos(self):
        return self.datos

    def get_padre(self):
        return self.padre

    def set_padre(self, padre):
        self.padre = padre

    def set_hijos(self, hijos):
        self.hijos = hijos

    def get_costo(self):
        return self.costo

    def set_costo(self, costo):
        self.costo = costo

    def igual(self, nodo):
        return self.datos == nodo.get_datos()

    def en_lista(self, lista):
        return any(self.igual(nodo) for nodo in lista)


def normalizar_precios(precios):
    normalizados = {}
    for empresa in EMPRESAS:
        normalizados[empresa] = {}
        for tipo in TIPOS:
            valor = precios.get(empresa, {}).get(tipo, DEFAULT_PRECIOS[empresa][tipo])
            try:
                valor = int(valor)
            except (TypeError, ValueError):
                valor = DEFAULT_PRECIOS[empresa][tipo]
            normalizados[empresa][tipo] = max(valor, 0)
    return normalizados


def heuristica(estado, precios):
    empresas_usadas = {empresa for empresa, _ in estado}
    tipos_cubiertos = {tipo for _, tipo in estado}
    pendientes = [tipo for tipo in TIPOS if tipo not in tipos_cubiertos]
    disponibles = [empresa for empresa in EMPRESAS if empresa not in empresas_usadas]

    estimacion = 0
    libres = list(disponibles)
    for tipo in pendientes:
        if not libres:
            break
        empresa_min = min(libres, key=lambda empresa: precios[empresa][tipo])
        estimacion += precios[empresa_min][tipo]
        libres.remove(empresa_min)
    return estimacion


def buscar_solucion_a(estado_inicial, precios):
    solucionado = False
    nodos_visitados = []
    nodos_frontera = []

    nodo_inicial = Nodo(estado_inicial)
    nodo_inicial.set_costo(0)
    nodos_frontera.append(nodo_inicial)

    while not solucionado and nodos_frontera:
        nodos_frontera.sort(key=lambda nodo: nodo.get_costo() + heuristica(nodo.get_datos(), precios))

        nodo = nodos_frontera.pop(0)
        nodos_visitados.append(nodo)

        estado = nodo.get_datos()

        if len(estado) == len(TIPOS):
            return nodo

        empresas_usadas = {empresa for empresa, _ in estado}
        tipos_cubiertos = {tipo for _, tipo in estado}
        pendientes = [tipo for tipo in TIPOS if tipo not in tipos_cubiertos]
        disponibles = [empresa for empresa in EMPRESAS if empresa not in empresas_usadas]

        siguiente_tipo = pendientes[0]
        lista_hijos = []

        for empresa in disponibles:
            nuevo_estado = estado + ((empresa, siguiente_tipo),)
            hijo = Nodo(nuevo_estado)
            hijo.set_padre(nodo)
            costo_paso = precios[empresa][siguiente_tipo]
            hijo.set_costo(nodo.get_costo() + costo_paso)
            lista_hijos.append(hijo)

            if not hijo.en_lista(nodos_visitados):
                if hijo.en_lista(nodos_frontera):
                    for existente in list(nodos_frontera):
                        if existente.igual(hijo) and existente.get_costo() > hijo.get_costo():
                            nodos_frontera.remove(existente)
                            nodos_frontera.append(hijo)
                else:
                    nodos_frontera.append(hijo)

        nodo.set_hijos(lista_hijos)

    return None


def resolver_asignacion(precios):
    precios_normalizados = normalizar_precios(precios)
    nodo_solucion = buscar_solucion_a((), precios_normalizados)

    if nodo_solucion is None:
        return None

    asignacion = [
        {
            "empresa": empresa,
            "tipo": tipo,
            "precio": precios_normalizados[empresa][tipo],
        }
        for empresa, tipo in sorted(nodo_solucion.get_datos(), key=lambda item: item[1])
    ]

    return {
        "costo_total": nodo_solucion.get_costo(),
        "asignacion": asignacion,
    }

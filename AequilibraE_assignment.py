from pathlib import Path

import pandas as pd
import numpy as np
import geopandas as gpd

from aequilibrae.matrix import AequilibraeMatrix
from aequilibrae.paths import Graph, TrafficAssignment, TrafficClass


######## Step 1: select the city and file paths ########
# 01 San Francisco   02 Seattle       03 Portland      04 Las Vegas    05 Chicago
# 06 New Orleans     07 Austin        08 Minneapolis   09 Dallas       10 Milwaukee
# 11 New York        12 Washington    13 Boston        14 Philadelphia 15 Pittsburgh
# 16 Miami           17 Atlanta       18 Phoenix       19 Denver       20 Honolulu
city_No = '01'

root = Path(__file__).resolve().parent
params = pd.read_csv(root / 'city_parameters.csv', index_col='city_no').loc[int(city_No)]
city = params['city']
city_folder = f'{int(city_No):02d}_{city}'
city_path = root / 'A unified and validated traffic dataset for 20 US cities' / city_folder
input_path = city_path / '01_Input_data'
AE_path = city_path / '03_AequilibraE_results'


######## Step 2: build the OD matrix ########
# Use the same centroid IDs for the graph and both OD axes, including zero-demand zones.
nodes = pd.read_csv(input_path / f'{city}_node.csv')
index = np.sort(nodes.loc[nodes['Tract_Node'] == 1, 'Node_ID'])
od = pd.read_csv(input_path / f'{city}_od.csv').pivot(index='O_ID', columns='D_ID', values='OD_Number')
if not od.index.isin(index).all() or not od.columns.isin(index).all():
    raise ValueError('The OD table contains a zone missing from the centroid nodes.')
od = od.reindex(index=index, columns=index).fillna(0)

# Apply the multiplier once to raw trips.
aem = AequilibraeMatrix()
aem.create_empty(zones=len(index), matrix_names=['matrix'])
aem.index[:] = index
aem.matrix['matrix'][:] = od.to_numpy() * params['od_multiplier']
aem.computational_view(['matrix'])

######## Step 3: match road classes in city_parameters.csv to shapefile link types ########
road_classes = {1: [1, 2], 2: [3], 3: [4, 5]}

######## Step 4: read the network shapefile ########
net = gpd.read_file(AE_path / f'{city}.shp', engine='pyogrio').rename(columns={
    'FROM_NODE_': 'a_node', 'TO_NODE_ID': 'b_node', 'LENGTH': 'length',
    'CAPACITY': 'capacity', 'FREE_SPEED': 'speed', 'LINK_TYPE': 'link_type'
})


######## Step 5: set speeds (km/h) and link capacities (veh/h) ########
connector = net['link_type'] > 10
net.loc[connector, 'speed'] = params['connector_speed']
net.loc[connector, 'capacity'] = params['connector_capacity']

for road_class, link_types in road_classes.items():
    mask = net['link_type'].isin(link_types)
    net.loc[mask, 'capacity'] = params[f'road_{road_class}_capacity_per_lane'] * net.loc[mask, 'LANES']
    net.loc[mask, 'speed'] = params[f'road_{road_class}_speed']

network = net[['a_node', 'b_node', 'capacity']].copy()
network['free_flow_time'] = net['length'] / net['speed'] * 60
network['a'] = params['alpha']
network['b'] = params['beta']
network['direction'] = 1

# Only centroid-to-road connectors need a new ID to distinguish the two directions.
network['link_id'] = net['LINK_ID']
reverse = connector & net['a_node'].isin(index)
network.loc[reverse, 'link_id'] += 10_000_000
if not network['link_id'].is_unique:
    raise ValueError('Duplicate link IDs after separating connector directions.')


######## Step 6: run the traffic assignment ########
g = Graph()
g.network = network.assign(link_id=network.index + 1)  # Compact IDs for AE only.
g.prepare_graph(index)
g.set_graph('free_flow_time')
g.set_skimming(['free_flow_time'])
g.set_blocked_centroid_flows(False)

assigclass = TrafficClass('car', g, aem)
assig = TrafficAssignment()
assig.set_classes([assigclass])
assig.set_cores(1)
assig.set_vdf(params['vdf'])
assig.set_vdf_parameters({'alpha': 'a', 'beta': 'b'})
assig.set_capacity_field('capacity')
assig.set_time_field('free_flow_time')
assig.max_iter = int(params['max_iter'])
assig.rgap_target = float(params['rgap_target'])
assig.set_algorithm(params['algorithm'])
assig.execute()

report = assig.report()
gap = report.rgap.iloc[-1]
print(f'{city}: {len(report)} iterations, relative gap = {gap:.8g}')
if gap > assig.rgap_target:
    print('Warning: the assignment did not reach the target relative gap.')

unreachable = ~np.isfinite(assigclass.results.skims.matrix['free_flow_time'])
unassigned = aem.matrix['matrix'][unreachable].sum()
if unassigned > 0:
    print(f'Warning: {unassigned:,.1f} trips could not be assigned to a path.')


######## Step 7: restore the link IDs and save the results ########
results = assig.results().loc[g.network['link_id']]
results.index = network['link_id']
network.to_csv(AE_path / 'network.csv')
results.to_csv(AE_path / 'assignment_result.csv')

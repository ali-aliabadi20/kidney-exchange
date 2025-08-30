import networkx as nx
import matplotlib.pyplot as plt

class Pair:
    def __init__(self, id, donor, recipient):
        self.id = id
        self.donor = donor.upper()
        self.recipient = recipient.upper()

class KidneyExchange:
    def __init__(self, pairs, max_cycle=3, max_chain=4, rule='longest'):
        self.pairs = pairs
        self.max_cycle = max_cycle
        self.max_chain = max_chain
        self.rule = rule
        self.graph = nx.DiGraph()
        self.compatibility = {
            'O': ['O', 'A', 'B', 'AB'],
            'A': ['A', 'AB'],
            'B': ['B', 'AB'],
            'AB': ['AB']
        }
        self.build_graph()

    def is_compatible(self, donor, recipient):
        return recipient in self.compatibility[donor]

    def build_graph(self):
        for pair in self.pairs:
            self.graph.add_node(pair.id)
        for a in self.pairs:
            for b in self.pairs:
                if a.id != b.id and self.is_compatible(a.donor, b.recipient):
                    self.graph.add_edge(a.id, b.id)

    def find_cycles(self):
        return [c for c in nx.simple_cycles(self.graph) if 2 <= len(c) <= self.max_cycle]

    def find_all_chains(self):
        chains = []
        for node in self.graph.nodes:
            self._dfs([node], chains)
        return chains

    def _dfs(self, path, chains):
        if len(path) > self.max_chain:
            return
        last = path[-1]
        for neighbor in self.graph.successors(last):
            if neighbor in path:
                continue
            new_chain = path + [neighbor]
            chains.append(new_chain)
            self._dfs(new_chain, chains)

    def choose_best_chain(self, chains):
        if not chains:
            return None
        if self.rule == 'longest':
            return max(chains, key=len)
        elif self.rule == 'most_O_donors':
            return max(chains, key=lambda chain: sum(self.pairs[i].donor == 'O' for i in chain))
        elif self.rule == 'openness':
            return max(chains, key=lambda chain: len(self.compatibility[self.pairs[chain[-1]].donor]))
        else:
            return chains[0]

    def run(self):
        result = []
        used_ids = set()

        for cycle in self.find_cycles():
            if not any(pid in used_ids for pid in cycle):
                result.append(('cycle', cycle))
                used_ids.update(cycle)

        while True:
            available_chains = [c for c in self.find_all_chains() if not any(x in used_ids for x in c)]
            best = self.choose_best_chain(available_chains)
            if not best:
                break
            result.append(('chain', best))
            used_ids.update(best)

        return result

    def draw(self, result):
        pos = nx.spring_layout(self.graph)
        plt.figure(figsize=(8, 6))
        nx.draw(self.graph, pos, with_labels=True, node_color='lightblue', node_size=1000)
        for kind, group in result:
            edges = list(zip(group, group[1:] + ([group[0]] if kind == 'cycle' else [])))
            color = 'red' if kind == 'cycle' else 'green'
            nx.draw_networkx_edges(self.graph, pos, edgelist=edges, edge_color=color, width=2)
        plt.title("Kidney Exchange Map")
        plt.show()

def main():
    print("== Simple Kidney Exchange System ==")
    try:
        n = int(input("How many pairs do we have? "))
        pairs = []
        for i in range(n):
            donor, recipient = input(f"Pair {i+1} (donor recipient): ").split()
            pairs.append(Pair(i, donor, recipient))

        max_cycle = int(input("Maximum cycle length: ") or 3)
        max_chain = int(input("Maximum chain length: ") or 4)
        rule = input("Chain rule (longest, most_O_donors, openness): ") or 'longest'

        system = KidneyExchange(pairs, max_cycle, max_chain, rule)
        result = system.run()

        print("\nResults:")
        for i, (kind, group) in enumerate(result, 1):
            print(f"{i}. {'Cycle' if kind == 'cycle' else 'Chain'}: {' -> '.join(f'Pair{x}' for x in group)}")

        system.draw(result)

        while True:
            ask = input("Do you want to check a chain? (y/n): ").lower()
            if ask != 'y':
                break
            chain = list(map(int, input("Pair numbers: ").split()))
            valid = all(system.graph.has_edge(chain[i], chain[i+1]) for i in range(len(chain) - 1))
            if valid:
                print("✅ Valid chain.")
                add = input("Add to results and graph? (y/n): ").lower()
                if add == 'y':
                    result.append(('chain', chain))
                    system.draw(result)
            else:
                print("❌ Invalid chain.")
    except:
        print("Input error! Please try again.")

if __name__ == '__main__':
    main()

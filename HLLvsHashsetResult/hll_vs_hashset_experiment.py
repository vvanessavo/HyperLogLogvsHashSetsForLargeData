import sys
import time
import random
import string
import uuid
from collections import defaultdict
import json
from hyperloglog import HyperLogLog

    
##Hyperloglog implementation
class HyperLogLog:
    def __init__(self, error_rate=0.01):
        # calculate number of registers needed
        self.b = max(4, int(-(-1.04 / error_rate) ** 2).bit_length())
        self.m = 2 ** self.b
        self.registers = [0] * self.m
        self.alpha = self._get_alpha()
        
    def _get_alpha(self):
        if self.m >= 128:
            return 0.7213 / (1 + 1.079 / self.m)
        elif self.m >= 64:
            return 0.709
        elif self.m >= 32:
            return 0.697
        else:
            return 0.673
            
    def _hash(self, value):
        # Simple hash function
        return hash(str(value)) & ((1 << 64) - 1)
        
    def _leading_zeros(self, value):
        """Count leading zeros in binary representation"""
        if value == 0:
            return 64
        return (value ^ (value - 1)).bit_length() - 1
        
    def add(self, value):
        h = self._hash(value)
        # use first b bits for register index
        j = h & (self.m - 1)
        # C]count leading zeros in remaining bits
        w = h >> self.b
        self.registers[j] = max(self.registers[j], self._leading_zeros(w) + 1)
        
    def __len__(self):
        # calculate harmonic mean
        raw_estimate = self.alpha * (self.m ** 2) / sum(2 ** (-x) for x in self.registers)
        
        # small range correction
        if raw_estimate <= 2.5 * self.m:
            zeros = self.registers.count(0)
            if zeros != 0:
                return int(self.m * (self.m / zeros))
                
        # large range correction
        if raw_estimate > (1/30) * (2 ** 32):
            return int(-2 ** 32 * (1 - raw_estimate / (2 ** 32)))
            
        return int(raw_estimate)
        
    def memory_size(self):
        # each register stores a small integer (typically 5-6 bits)
        return sys.getsizeof(self.registers) + sys.getsizeof(self)


def generate_unique_elements(n, element_type='uuid'):
    """Generate n unique elements of specified type"""
    elements = set()
    
    if element_type == 'uuid':
        while len(elements) < n:
            elements.add(str(uuid.uuid4()))
    elif element_type == 'user_id':
        while len(elements) < n:
            elements.add(f"user_{random.randint(1000000, 9999999)}")
    elif element_type == 'ip':
        while len(elements) < n:
            elements.add(f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}")
    else:  # random string
        while len(elements) < n:
            length = random.randint(8, 16)
            elements.add(''.join(random.choices(string.ascii_letters + string.digits, k=length)))
    
    return list(elements)


def run_comparison(dataset_size, element_type='uuid', num_trials=3):
    """Run comparison for a given dataset size"""
    print(f"\n{'='*60}")
    print(f"Testing with {dataset_size:,} unique elements ({element_type})")
    print(f"{'='*60}")
    
    results = {
        'dataset_size': dataset_size,
        'element_type': element_type,
        'trials': []
    }
    
    for trial in range(num_trials):
        print(f"\nTrial {trial + 1}/{num_trials}...")
        
        # Generate unique elements
        print("  Generating data...")
        elements = generate_unique_elements(dataset_size, element_type)
        
        trial_result = {}
        
        # Test Hash Set
        print("  Testing Hash Set...")
        hash_set = set()
        start_time = time.time()
        
        for element in elements:
            hash_set.add(element)
        
        hash_time = time.time() - start_time
        hash_memory = sys.getsizeof(hash_set)
        
        # add memory for elements themselves (rough estimate)
        for elem in list(hash_set)[:100]:  # Sample to estimate
            hash_memory += sys.getsizeof(elem)
        hash_memory = hash_memory + (len(hash_set) - 100) * (sys.getsizeof(elem) if hash_set else 0)
        
        hash_count = len(hash_set)
        
        trial_result['hash_set'] = {
            'count': hash_count,
            'memory_bytes': hash_memory,
            'memory_kb': hash_memory / 1024,
            'memory_mb': hash_memory / (1024 * 1024),
            'time_seconds': hash_time,
            'error_percent': 0.0
        }
        
        # test HyperLogLog
        print("  Testing HyperLogLog...")
        hll = HyperLogLog(0.01)  # Target 1% error rate
        start_time = time.time()
        
        for element in elements:
            hll.add(element)
        
        hll_time = time.time() - start_time
        
        if hasattr(hll, 'memory_size'):
            hll_memory = hll.memory_size()
        else:
            hll_memory = sys.getsizeof(hll)
            if hasattr(hll, 'registers'):
                hll_memory += sys.getsizeof(hll.registers)
        
        hll_count = len(hll)
        hll_error = abs(hll_count - hash_count) / hash_count * 100
        
        trial_result['hyperloglog'] = {
            'count': hll_count,
            'estimated': hll_count,
            'actual': hash_count,
            'memory_bytes': hll_memory,
            'memory_kb': hll_memory / 1024,
            'memory_mb': hll_memory / (1024 * 1024),
            'time_seconds': hll_time,
            'error_percent': hll_error
        }
        
        # calculate savings
        memory_savings = (1 - hll_memory / hash_memory) * 100
        time_ratio = hash_time / hll_time if hll_time > 0 else 0
        
        trial_result['comparison'] = {
            'memory_savings_percent': memory_savings,
            'memory_ratio': hash_memory / hll_memory if hll_memory > 0 else 0,
            'time_ratio': time_ratio
        }
        
        results['trials'].append(trial_result)
        
        # print trial summary
        print(f"\n  Results (Trial {trial + 1}):")
        print(f"    Hash Set:     {hash_count:,} elements, {hash_memory/1024:.2f} KB, {hash_time:.4f}s")
        print(f"    HyperLogLog:  {hll_count:,} elements (~{hll_error:.2f}% error), {hll_memory/1024:.2f} KB, {hll_time:.4f}s")
        print(f"    Memory Savings: {memory_savings:.2f}%")
    
    # Calculate averages across trials
    avg_hll_error = sum(t['hyperloglog']['error_percent'] for t in results['trials']) / num_trials
    avg_hll_memory = sum(t['hyperloglog']['memory_kb'] for t in results['trials']) / num_trials
    avg_hash_memory = sum(t['hash_set']['memory_kb'] for t in results['trials']) / num_trials
    avg_savings = sum(t['comparison']['memory_savings_percent'] for t in results['trials']) / num_trials
    
    results['averages'] = {
        'hll_error_percent': avg_hll_error,
        'hll_memory_kb': avg_hll_memory,
        'hash_memory_kb': avg_hash_memory,
        'memory_savings_percent': avg_savings
    }
    
    print(f"\n  Average Results:")
    print(f"    HLL Error: {avg_hll_error:.2f}%")
    print(f"    HLL Memory: {avg_hll_memory:.2f} KB")
    print(f"    Hash Set Memory: {avg_hash_memory:.2f} KB")
    print(f"    Memory Savings: {avg_savings:.2f}%")
    
    return results


def main():
    """Run full experiment"""
    print("="*60)
    print("HyperLogLog vs Hash Set Experiment")
    print("CSI 4103 - Group 7")
    print("="*60)
    
    # Test configurations
    dataset_sizes = [
        1_000,      # 1K
        5_000,      # 5K (near crossover point)
        10_000,     # 10K
        50_000,     # 50K
        100_000,    # 100K
        500_000,    # 500K
        1_000_000,  # 1M
    ]

    num_trials = 3
    element_type = 'uuid'
    
    all_results = []
    
    for size in dataset_sizes:
        try:
            results = run_comparison(size, element_type, num_trials)
            all_results.append(results)
        except MemoryError:
            print(f"\n⚠️  Memory error at {size:,} elements - stopping experiment")
            break
        except KeyboardInterrupt:
            print(f"\n⚠️  Experiment interrupted by user")
            break
    
    # save results
    output_file = 'experiment_results.json'
    with open(output_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n{'='*60}")
    print(f"Experiment complete! Results saved to {output_file}")
    print(f"{'='*60}")
    
    # Print summary table
    print("\n\nSUMMARY TABLE")
    print("="*60)
    print(f"{'Size':<12} {'HLL Mem (KB)':<14} {'Hash Mem (KB)':<14} {'Savings %':<12} {'Error %':<10}")
    print("-"*60)
    
    for result in all_results:
        size = result['dataset_size']
        avg = result['averages']
        print(f"{size:>10,}  {avg['hll_memory_kb']:>12.2f}  {avg['hash_memory_kb']:>12.2f}  {avg['memory_savings_percent']:>10.2f}  {avg['hll_error_percent']:>8.2f}")
    
    # crossover point
    print("\n\nCROSSOVER POINT ANALYSIS")
    print("="*60)
    for i, result in enumerate(all_results):
        hll_mem = result['averages']['hll_memory_kb']
        hash_mem = result['averages']['hash_memory_kb']
        
        if hll_mem < hash_mem:
            print(f"HyperLogLog becomes more memory-efficient at ~{result['dataset_size']:,} unique elements")
            if i > 0:
                prev_size = all_results[i-1]['dataset_size']
                print(f"  (Crossover between {prev_size:,} and {result['dataset_size']:,} elements)")
            break
    
    return all_results


if __name__ == "__main__":
    results = main()
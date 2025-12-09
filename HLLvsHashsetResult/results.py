"""
Visualization Script for HyperLogLog vs Hash Set Experiment
Creates graphs for the presentation
"""

import json
import matplotlib.pyplot as plt
import numpy as np

def load_results(filename='experiment_results.json'):
    """Load experiment results from JSON file"""
    with open(filename, 'r') as f:
        return json.load(f)

def create_visualizations(results):
    """Create all visualization graphs"""
    
    # Extract data
    sizes = [r['dataset_size'] for r in results]
    hll_memory = [r['averages']['hll_memory_kb'] for r in results]
    hash_memory = [r['averages']['hash_memory_kb'] for r in results]
    hll_error = [r['averages']['hll_error_percent'] for r in results]
    memory_savings = [r['averages']['memory_savings_percent'] for r in results]
    
    # Set style
    plt.style.use('seaborn-v0_8-darkgrid')
    colors = {
        'hash': '#24629A',
        'hll': '#EA9C4B',
        'accent': '#93AFDE'
    }
    
    # Create figure with 4 subplots
    fig = plt.figure(figsize=(16, 12))
    
    # 1. Memory Usage Comparison (Log Scale)
    ax1 = plt.subplot(2, 2, 1)
    ax1.plot(sizes, hash_memory, 'o-', linewidth=2, markersize=8, 
             color=colors['hash'], label='Hash Set')
    ax1.plot(sizes, hll_memory, 's-', linewidth=2, markersize=8, 
             color=colors['hll'], label='HyperLogLog')
    ax1.set_xlabel('Number of Unique Elements', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Memory Usage (KB, log scale)', fontsize=12, fontweight='bold')
    ax1.set_title('Memory Usage Comparison', fontsize=14, fontweight='bold', pad=20)
    ax1.set_xscale('log')
    ax1.set_yscale('log')
    ax1.grid(True, alpha=0.3)
    ax1.legend(fontsize=11, loc='upper left')
    
    # Add annotations
    if len(sizes) > 0:
        # Annotate last point
        ax1.annotate(f'{hash_memory[-1]:.0f} KB', 
                    xy=(sizes[-1], hash_memory[-1]),
                    xytext=(10, 10), textcoords='offset points',
                    fontsize=9, color=colors['hash'])
        ax1.annotate(f'{hll_memory[-1]:.0f} KB', 
                    xy=(sizes[-1], hll_memory[-1]),
                    xytext=(10, -15), textcoords='offset points',
                    fontsize=9, color=colors['hll'])
    
    # 2. HyperLogLog Error Rate
    ax2 = plt.subplot(2, 2, 2)
    ax2.plot(sizes, hll_error, 'o-', linewidth=2, markersize=8, 
             color=colors['hll'])
    ax2.axhline(y=2, color='red', linestyle='--', linewidth=1.5, 
                label='Expected ~2% Error', alpha=0.7)
    ax2.set_xlabel('Number of Unique Elements', fontsize=12, fontweight='bold')
    ax2.set_ylabel('Error Rate (%, log scale)', fontsize=12, fontweight='bold')
    ax2.set_title('HyperLogLog Accuracy', fontsize=14, fontweight='bold', pad=20)
    ax2.set_xscale('log')
    ax2.set_yscale('log')  # Use log scale for y-axis to show full range
    ax2.grid(True, alpha=0.3)
    ax2.legend(fontsize=11)
    # Set y-limits to show both small and large errors clearly
    min_error = min(hll_error) if hll_error else 0.1
    max_error = max(hll_error) if hll_error else 100
    ax2.set_ylim(min_error * 0.5, max_error * 1.5)
    
    # Add average error annotation (only for large datasets ≥50K)
    large_dataset_errors = [e for s, e in zip(sizes, hll_error) if s >= 50000]
    if large_dataset_errors:
        avg_error_large = np.mean(large_dataset_errors)
        ax2.text(0.05, 0.95, f'Average Error (≥50K): {avg_error_large:.2f}%', 
                 transform=ax2.transAxes, fontsize=11,
                 verticalalignment='top', bbox=dict(boxstyle='round', 
                 facecolor='wheat', alpha=0.5))
    else:
        avg_error = np.mean(hll_error)
        ax2.text(0.05, 0.95, f'Average Error: {avg_error:.2f}%', 
                 transform=ax2.transAxes, fontsize=11,
                 verticalalignment='top', bbox=dict(boxstyle='round', 
                 facecolor='wheat', alpha=0.5))
    
    # 3. Memory Savings
    ax3 = plt.subplot(2, 2, 3)
    bars = ax3.bar(range(len(sizes)), memory_savings, color=colors['accent'], 
                   edgecolor='black', linewidth=1.5)
    ax3.set_xlabel('Dataset Size', fontsize=12, fontweight='bold')
    ax3.set_ylabel('Memory Savings (%)', fontsize=12, fontweight='bold')
    ax3.set_title('Memory Savings with HyperLogLog', fontsize=14, fontweight='bold', pad=20)
    ax3.set_xticks(range(len(sizes)))
    ax3.set_xticklabels([f'{s/1000:.0f}K' if s < 1_000_000 else f'{s/1_000_000:.1f}M' 
                         for s in sizes], rotation=45)
    ax3.grid(True, alpha=0.3, axis='y')
    ax3.set_ylim(0, 105)
    
    # Add value labels on bars
    for i, (bar, saving) in enumerate(zip(bars, memory_savings)):
        height = bar.get_height()
        ax3.text(bar.get_x() + bar.get_width()/2., height,
                f'{saving:.1f}%', ha='center', va='bottom', fontsize=9)
    
    # 4. Memory Ratio (Hash/HLL)
    ax4 = plt.subplot(2, 2, 4)
    memory_ratios = [h/hll if hll > 0 else 0 for h, hll in zip(hash_memory, hll_memory)]
    ax4.plot(sizes, memory_ratios, 'o-', linewidth=2, markersize=8, 
             color=colors['hash'])
    ax4.set_xlabel('Number of Unique Elements', fontsize=12, fontweight='bold')
    ax4.set_ylabel('Memory Ratio (Hash Set / HLL)', fontsize=12, fontweight='bold')
    ax4.set_title('How Much More Memory Hash Sets Use', fontsize=14, fontweight='bold', pad=20)
    ax4.set_xscale('log')
    ax4.grid(True, alpha=0.3)
    
    # Add annotation for largest dataset
    if memory_ratios:
        max_ratio = max(memory_ratios)
        max_idx = memory_ratios.index(max_ratio)
        ax4.annotate(f'{max_ratio:.1f}x more memory', 
                    xy=(sizes[max_idx], memory_ratios[max_idx]),
                    xytext=(20, 20), textcoords='offset points',
                    fontsize=10, color=colors['hash'],
                    bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.5),
                    arrowprops=dict(arrowstyle='->', color=colors['hash']))
    
    plt.suptitle('HyperLogLog vs Hash Set: Experimental Results', 
                 fontsize=16, fontweight='bold', y=0.995)
    plt.tight_layout()
    plt.savefig('experiment_results.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: experiment_results.png")
    plt.close()
    
    # Create individual graphs for presentation slides
    create_individual_graphs(sizes, hash_memory, hll_memory, hll_error, 
                            memory_savings, colors)

def create_individual_graphs(sizes, hash_memory, hll_memory, hll_error, 
                            memory_savings, colors):
    """Create individual graphs for presentation slides"""
    
    # Graph 1: Memory Comparison (for slide)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(sizes, hash_memory, 'o-', linewidth=3, markersize=10, 
            color=colors['hash'], label='Hash Set')
    ax.plot(sizes, hll_memory, 's-', linewidth=3, markersize=10, 
            color=colors['hll'], label='HyperLogLog')
    ax.set_xlabel('Number of Unique Elements', fontsize=14, fontweight='bold')
    ax.set_ylabel('Memory Usage (KB)', fontsize=14, fontweight='bold')
    ax.set_title('Memory Usage: Hash Set vs HyperLogLog', fontsize=16, fontweight='bold')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=13, loc='upper left')
    plt.tight_layout()
    plt.savefig('graph_memory_comparison.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: graph_memory_comparison.png")
    plt.close()
    
    # Graph 2: Error Rate (for slide)
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(sizes, hll_error, 'o-', linewidth=3, markersize=10, color=colors['hll'])
    ax.axhline(y=2, color='red', linestyle='--', linewidth=2, 
               label='Expected ~2% Error', alpha=0.7)
    ax.set_xlabel('Number of Unique Elements', fontsize=14, fontweight='bold')
    ax.set_ylabel('Error Rate (%, log scale)', fontsize=14, fontweight='bold')
    ax.set_title('HyperLogLog Error Rate Across Dataset Sizes', 
                fontsize=16, fontweight='bold')
    ax.set_xscale('log')
    ax.set_yscale('log')  # Use log scale to show full range clearly
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=13)
    # Set limits to show both extremes clearly
    ax.set_ylim(0.3, 2500)  # From ~0.5% to well above 1640%
    plt.tight_layout()
    plt.savefig('graph_error_rate.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: graph_error_rate.png")
    plt.close()
    
    # Graph 3: Summary Table as Image
    fig, ax = plt.subplots(figsize=(12, 6))
    ax.axis('tight')
    ax.axis('off')
    
    table_data = []
    table_data.append(['Dataset Size', 'Hash Set (KB)', 'HLL (KB)', 'Savings (%)', 'Error (%)'])
    
    for i, size in enumerate(sizes):
        size_str = f'{size:,}'
        hash_str = f'{hash_memory[i]:.1f}'
        hll_str = f'{hll_memory[i]:.1f}'
        savings_str = f'{memory_savings[i]:.1f}%'
        error_str = f'{hll_error[i]:.2f}%'
        table_data.append([size_str, hash_str, hll_str, savings_str, error_str])
    
    table = ax.table(cellText=table_data, cellLoc='center', loc='center',
                     colWidths=[0.2, 0.2, 0.2, 0.2, 0.2])
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 2)
    
    # Style header row
    for i in range(5):
        table[(0, i)].set_facecolor('#24629A')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    # Alternate row colors
    for i in range(1, len(table_data)):
        for j in range(5):
            if i % 2 == 0:
                table[(i, j)].set_facecolor('#F3F5F5')
            else:
                table[(i, j)].set_facecolor('white')
    
    plt.title('Experimental Results Summary', fontsize=18, fontweight='bold', pad=20)
    plt.savefig('table_summary.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: table_summary.png")
    plt.close()

def print_summary_stats(results):
    """Print summary statistics"""
    print("\n" + "="*60)
    print("EXPERIMENT SUMMARY STATISTICS")
    print("="*60)
    
    sizes = [r['dataset_size'] for r in results]
    hll_errors = [r['averages']['hll_error_percent'] for r in results]
    savings = [r['averages']['memory_savings_percent'] for r in results]
    
    print(f"\nDatasets tested: {len(results)}")
    print(f"Size range: {min(sizes):,} to {max(sizes):,} unique elements")
    print(f"\nAverage HLL Error: {np.mean(hll_errors):.2f}% (σ = {np.std(hll_errors):.2f}%)")
    print(f"Min Error: {min(hll_errors):.2f}%")
    print(f"Max Error: {max(hll_errors):.2f}%")
    print(f"\nAverage Memory Savings: {np.mean(savings):.2f}%")
    print(f"Max Memory Savings: {max(savings):.2f}%")
    
    # Find crossover point
    for i, result in enumerate(results):
        hll_mem = result['averages']['hll_memory_kb']
        hash_mem = result['averages']['hash_memory_kb']
        
        if hll_mem < hash_mem:
            print(f"\nCrossover Point: ~{result['dataset_size']:,} elements")
            print(f"  (HLL becomes more memory-efficient)")
            break

def main():
    """Main visualization function"""
    try:
        results = load_results()
        print(f"Loaded {len(results)} experiment results")
        
        create_visualizations(results)
        print_summary_stats(results)
        
        print("\n" + "="*60)
        print("All visualizations created successfully!")
        print("="*60)
        print("\nFiles created:")
        print("  • experiment_results.png (4-panel overview)")
        print("  • graph_memory_comparison.png (for presentation)")
        print("  • graph_error_rate.png (for presentation)")
        print("  • table_summary.png (for presentation)")
        
    except FileNotFoundError:
        print("Error: experiment_results.json not found!")
        print("Please run hll_vs_hashset_experiment.py first.")
    except Exception as e:
        print(f"Error creating visualizations: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
/* Build (from b310/rebuild/host/):
 *   gcc -I../../pre-pin/uhd-1c0dfa23d/host/lib/usrp/b300/inchworm/user/libnifpga-usrp/src -o dmaheap_calc dmaheap_calc.c && ./dmaheap_calc
 */
#include <stdio.h>
#include <sys/ioctl.h>
#include "linux/dma-heap.h"
int main(void){
  printf("DMA_HEAP_IOC_MAGIC          = '%c' (0x%02X)\n", DMA_HEAP_IOC_MAGIC, DMA_HEAP_IOC_MAGIC);
  printf("sizeof(struct dma_heap_allocation_data) = %zu\n", sizeof(struct dma_heap_allocation_data));
  printf("DMA_HEAP_IOCTL_ALLOC        = 0x%08lX  dir=%lu nr=%lu type=0x%02lX size=%lu\n",
    (unsigned long)DMA_HEAP_IOCTL_ALLOC, (unsigned long)_IOC_DIR(DMA_HEAP_IOCTL_ALLOC),
    (unsigned long)_IOC_NR(DMA_HEAP_IOCTL_ALLOC), (unsigned long)_IOC_TYPE(DMA_HEAP_IOCTL_ALLOC),
    (unsigned long)_IOC_SIZE(DMA_HEAP_IOCTL_ALLOC));
  return 0;
}

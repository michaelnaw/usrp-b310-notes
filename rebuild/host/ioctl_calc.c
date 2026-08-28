/* Build (from b310/rebuild/host/):
 *   gcc -I../../pre-pin/uhd-1c0dfa23d/host/lib/usrp/b300/inchworm/user/libnifpga-usrp/src -o ioctl_calc ioctl_calc.c && ./ioctl_calc
 */
/* Computes the numeric values of the nib310rio ioctl request codes from the
 * vendored UAPI header, pre-pin/uhd-1c0dfa23d/host/lib/usrp/b300/inchworm/user/libnifpga-usrp/src/nib310rio.h
 * (x86-64 Linux, asm-generic _IOC encoding: dir<<30 | size<<16 | type<<8 | nr). */
#include <stdio.h>
#include <sys/ioctl.h>
#include "nib310rio.h"
#define P(x, argsz) printf("%-28s 0x%08lX  dir=%lu nr=%3lu type=%3lu size=%4lu  %s\n", #x, (unsigned long)x, \
    (unsigned long)_IOC_DIR(x), (unsigned long)_IOC_NR(x), (unsigned long)_IOC_TYPE(x), (unsigned long)_IOC_SIZE(x), argsz)
int main(void){
    printf("magic = %d (0x%02X)\n", NIB310RIO_IOC_MAGIC, NIB310RIO_IOC_MAGIC);
    printf("sizeof(struct ioctl_nib310rio_array)          = %zu (+count*4 payload)\n", sizeof(struct ioctl_nib310rio_array));
    printf("sizeof(struct ioctl_nib310rio_fifo_set_buf)   = %zu\n", sizeof(struct ioctl_nib310rio_fifo_set_buf));
    printf("sizeof(struct ioctl_nib310rio_fifo_acquire)   = %zu\n", sizeof(struct ioctl_nib310rio_fifo_acquire));
    printf("sizeof(struct ioctl_nib310rio_irq_wait)       = %zu\n", sizeof(struct ioctl_nib310rio_irq_wait));
    printf("sizeof(struct ioctl_nib310rio_reg32)          = %zu\n", sizeof(struct ioctl_nib310rio_reg32));
    printf("sizeof(struct ioctl_nib310rio_reg64)          = %zu\n\n", sizeof(struct ioctl_nib310rio_reg64));
    P(NIB310RIO_IOC_FIFO_STOP,      "none");
    P(NIB310RIO_IOC_FIFO_START,     "none");
    P(NIB310RIO_IOC_FIFO_SET_BUF,   "struct ioctl_nib310rio_fifo_set_buf");
    P(NIB310RIO_IOC_FIFO_ACQUIRE,   "struct ioctl_nib310rio_fifo_acquire");
    P(NIB310RIO_IOC_FIFO_RELEASE,   "__u64");
    P(NIB310RIO_IOC_FIFO_GET_AVAIL, "__u64");
    P(NIB310RIO_IOC_IRQ_CTX_ALLOC,  "__u32");
    P(NIB310RIO_IOC_IRQ_CTX_FREE,   "__u32");
    P(NIB310RIO_IOC_IRQ_WAIT,       "struct ioctl_nib310rio_irq_wait");
    P(NIB310RIO_IOC_IRQ_ACK,        "__u32");
    P(NIB310RIO_IOC_PEEK32,         "struct ioctl_nib310rio_reg32");
    P(NIB310RIO_IOC_POKE32,         "struct ioctl_nib310rio_reg32");
    P(NIB310RIO_IOC_PEEK64,         "struct ioctl_nib310rio_reg64");
    P(NIB310RIO_IOC_POKE64,         "struct ioctl_nib310rio_reg64");
    return 0;
}

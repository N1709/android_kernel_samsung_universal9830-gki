/* Freestanding aarch64 init for QEMU GKI smoke tests. */
typedef unsigned long u64;

static long sc(long n, long a, long b, long c, long d, long e)
{
	register long x0 __asm__("x0") = a;
	register long x1 __asm__("x1") = b;
	register long x2 __asm__("x2") = c;
	register long x3 __asm__("x3") = d;
	register long x4 __asm__("x4") = e;
	register long x8 __asm__("x8") = n;
	__asm__ volatile("svc #0" : "+r"(x0)
			 : "r"(x1), "r"(x2), "r"(x3), "r"(x4), "r"(x8)
			 : "memory");
	return x0;
}

static u64 slen(const char *s) { u64 n = 0; while (s[n]) n++; return n; }
static void puts(const char *s) { sc(64, 1, (long)s, (long)slen(s), 0, 0); }

static void cat(const char *path)
{
	long fd = sc(56, -100, (long)path, 0, 0, 0);	/* openat */
	char buf[512];
	long n;
	if (fd < 0) { puts("  <open failed>\n"); return; }
	while ((n = sc(63, fd, (long)buf, sizeof(buf), 0, 0)) > 0)
		sc(64, 1, (long)buf, n, 0, 0);
	sc(57, fd, 0, 0, 0, 0);
}

void _start(void)
{
	puts("\n=== GKI 6.12 QEMU smoke test ===\n");
	sc(34, -100, (long)"/proc", 0755, 0, 0);	/* mkdirat */
	sc(34, -100, (long)"/sys", 0755, 0, 0);
	sc(34, -100, (long)"/dev", 0755, 0, 0);
	sc(40, (long)"proc", (long)"/proc", (long)"proc", 0, 0);  /* mount */
	sc(40, (long)"sysfs", (long)"/sys", (long)"sysfs", 0, 0);
	sc(40, (long)"devtmpfs", (long)"/dev", (long)"devtmpfs", 0, 0);
	puts("-- /proc/version --\n");
	cat("/proc/version");
	puts("-- /proc/cmdline --\n");
	cat("/proc/cmdline");
	puts("-- /proc/cpuinfo (first 400 bytes) --\n");
	cat("/proc/cpuinfo");
	puts("=== SMOKE TEST DONE ===\n");
	for (;;)
		sc(142, 0x4321fedc, 0, 0, 0, 0);	/* reboot(POWER_OFF) */
}

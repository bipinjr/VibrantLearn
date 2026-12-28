/**
 * The study app and the teacher portal keep separate sign-ins, so one browser can have a student
 * in one tab and a teacher in another. Students use Supabase's default cookie name.
 */
export const isTeachPath = (path: string) => path === "/teach" || /^\/teach[/?#]/.test(path);

export const sessionCookie = (teacher: boolean) => (teacher ? { cookieOptions: { name: "sb-vl-teacher-auth-token" } } : {});

import "./style.css";
export const metadata={title:"ORCHESTRA AI",description:"منصة تنسيق الذكاء الاصطناعي"};
export default function Layout({children}:{children:React.ReactNode}){
 return <html lang="ar" dir="rtl"><body>{children}</body></html>;
}

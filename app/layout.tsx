import "./globals.css";
export const metadata = { title: "Offer Check", description: "Check a job offer before you pay or share anything." };
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <head><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Anek+Latin:wdth,wght@75..125,400..800&display=swap" /></head>
      <body>{children}</body>
    </html>
  );
}

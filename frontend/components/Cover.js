export default function Cover({ url, size = 48, alt = "" }) {
  if (!url) return <div className="cover cover-empty" style={{ width: size, height: size }} />;
  // eslint-disable-next-line @next/next/no-img-element
  return <img className="cover" src={url} alt={alt} width={size} height={size} />;
}

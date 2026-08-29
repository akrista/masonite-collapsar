import {
  Select,
  SelectContent,
  SelectGroup,
  SelectItem,
  SelectLabel,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Link } from "react-router-dom";
import { useEffect, useState } from "react";
import axios from "axios";

export function BelongsToField(props: any) {
  const [options, setOptions] = useState<any[]>([]);
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);

  useEffect(() => {
    if (props.renderForDisplay || !props.fieldConfig?.options_url) {
      return;
    }

    const controller = new AbortController();
    const loadOptions = async () => {
      setLoading(true);
      setError(false);
      try {
        const response = await axios.get(props.fieldConfig.options_url, {
          params: { search, per_page: 50 },
          signal: controller.signal,
        });
        setOptions(response.data.data);
      } catch (requestError: any) {
        if (!axios.isCancel(requestError)) {
          setError(true);
        }
      } finally {
        setLoading(false);
      }
    };

    const timeout = window.setTimeout(loadOptions, 250);
    return () => {
      window.clearTimeout(timeout);
      controller.abort();
    };
  }, [props.renderForDisplay, props.fieldConfig?.options_url, search]);

  const onValueChange = (value: any) => {
    props.onChange(value);
  }

  const displayRender = () => {
    return <Link className="text-primary hover:underline" to={`/resource/${props.relation_urikey}/${props.value}`}>{props.relation_label}</Link>;
  }

  if (props.renderForDisplay || !props.fieldConfig) {
    return displayRender();
  }

  return (
    <Select
      id={props.id}
      onValueChange={onValueChange}
      onBlur={props.onBlur}
      name={props.name}
      disabled={props.disabled}
      defaultValue={props?.value?.toString()}
      ref={props.ref}
    >
      <SelectTrigger className="w-[180px]">
        <SelectValue placeholder="Select an option" />
      </SelectTrigger>
      <SelectContent>
        <div className="p-1">
          <input
            className="w-full rounded border px-2 py-1 text-sm"
            placeholder="Search..."
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            onKeyDown={(event) => event.stopPropagation()}
          />
        </div>
        {loading && <SelectLabel>Loading...</SelectLabel>}
        {error && <SelectLabel>Unable to load options</SelectLabel>}
        {!loading && !error && options.map((option: any, key) => {
          return (
            <SelectItem key={key} value={option?.value?.toString() || option}>
              {option?.label || option}
            </SelectItem>
          );
        })}
        {!loading && !error && options.length === 0 && <SelectLabel>No options found</SelectLabel>}
      </SelectContent>
    </Select>
  );
}
